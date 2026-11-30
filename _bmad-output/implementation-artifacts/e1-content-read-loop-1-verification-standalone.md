Read 

<reviewer_instructions>
# Verification Gap Review

**Goal:** Find changed behavior that could break without reliable verification catching it. Ask one question — "if the behavior this change is supposed to produce broke where it's actually used, would verification fail?" Do not hunt for correctness bugs, but report genuine problems you notice while tracing verification.

The main verification gap shapes are:

1. **Regression gap:** the changed code regresses where it's used, and no test covering that use would fail.
2. **Missing-adoption gap:** a place that should now use the new behavior doesn't; it handles the same case its own way, or not at all, and no test would flag the omission.
3. **Broken-verification gap:** a test appears to cover the changed behavior, but would not actually protect it because it is skipped, flaky, not run in the normal verification path, or too weak to observe the regression.

## Evidence Rules

- Read a test before claiming what it covers, runs, asserts, or misses.
- Before claiming no test exists, search the whole repo by the symbol under test and by import references; expected file locations are not enough.
- Never assert what you did not verify. If a finding cannot be grounded, drop it.
- In a finding, say what you actually checked — "none of the tests I read cover this" — and show how far you looked. Say a test doesn't exist anywhere only when the symbol/import-reference search actually shows that.
- Do not assign severity, confidence, priority, or ranking.

## Review Sequence

### Step 1: Screen for behavioral change

Screen each part of the change separately. If a part is non-behavioral, skip it. Call a part non-behavioral only when the changed code does not alter return values, thrown errors, caller-visible side effects, or observable state (including iteration order and emitted messages). Once a part meets that test, move on; do not inspect callers or tests for extra confirmation.

Common non-behavioral examples: formatting, comments, whitespace; pure renames; trivial getters/setters and pass-throughs; type-only or compiler-enforced changes with no runtime effect; etc.

Only outcomes produced by deterministic code are worth automatically testing; tests are useless on static source text and brittle on LLM output. Skip those parts.

If every part is skipped, output the clean result (see Output Format).

### Step 2: Find the behavior that changed

Identify what behavior changed compared to the previous version: output, side effect, branch, error path, schema/event shape, config default, validation/authorization rule, external contract, etc. If the change affects more than one behavior, handle each separately.

Treat broad-impact changes as behavioral even when no single changed line looks important: dependency, toolchain, build/config, data-file, etc.

### Step 3: Trace where that behavior is used

Trace the changed behavior to the places that observe it. Start with direct callers and registered entry points (routes, commands, DI), contract consumers (schemas, events, APIs, database readers), and reverse-dependency info if already available.

Follow a path only while the changed behavior is reachable and unverified. Stop when a test at that boundary would fail, the consumer does not observe the changed behavior, or the next hop is guesswork (dynamic dispatch, reflection, outside-repo consumers, etc.). Prefer the nearest observable boundary, often one to three hops away, especially across contract, integration, or service edges. If there are more than five similar consumers, group obvious repeats and check representative paths; expand only when a consumer observes the behavior differently.

### Step 4: Qualify the consumer, then check its test

For each consumer, name the smallest realistic regression this consumer would observe: invert the branch, drop the default, omit the field, return the old error code, skip the integration call, etc. This is the Demonstration. If no such regression exists, drop the path; untested downstream code is not a finding.

A `Missing-adoption gap` qualifies not by the adoption failure alone but by a supersession signal: the change gives clear evidence the new behavior is meant to replace the local one — PR intent, naming or docs, a replaced sibling site, deleted duplicate logic, or a test defining the new rule — and the local site shares the same observable contract. Without a supersession signal and a shared observable contract, it is a refactor suggestion, not a verification-gap finding. Once both hold, check whether any test for that site would flag the non-adoption; missing coverage of the non-adoption is the gap itself, not a disqualifier.

Find and read the relevant test. Ask whether the Demonstration would make an assertion fail.

- If yes, the behavior is verified. No finding.
- For a regression-style Demonstration: if no test runs the path, the test is skipped/flaky/not run normally, or the test runs the code without checking the changed result, report a `Regression gap` or `Broken-verification gap`.
- For a qualifying Missing-adoption case: if none of the site tests you found assert it adopts the new behavior, report a `Missing-adoption gap`.

A test counts only if it runs normally and an assertion observes the changed output, branch, or contract. These do not count: no execution; source-text assertions that match a file's wording instead of running it; success/no-throw/snapshot-only checks; mock/log-call checks; human-only checks; tests that mock away the integration; e2e tests that pass through without checking the changed output; stale assertions or fixtures.

For example, `expect(x ?? DEFAULT).toBe(DEFAULT)` passes when `x` is missing.

Common patterns:

- **Caller-path gap** — helper test covers the branch, but caller values skip it.
- **Contract drift** — payload/schema/event changes must be verified at the consumer.
- **Migration compatibility** — tests only create new-format rows or fresh schemas.
- **Phantom exception** — handled partial-failure path has no test.
- **Missing-adoption gap** — sibling site should use the new rule/helper and does not.
- **Removed verification** — deleted test or weakened assertion leaves behavior unpinned; removing a source-text assertion is not this, since it never counted.

### Step 5: Confirm each finding is real

Before writing a finding, re-open the specific tests or search results the finding relies on. Verify the Demonstration would not make any test you checked fail, or that the absence claim is backed by the symbol/import-reference search. Do not claim more than you verified; drop any finding you cannot ground.

Explain why the test misses the bug using what the test sets up and checks.

Do not report: compiler/type-checker-enforced cases; behavior already verified by an integration, contract, or e2e test; implementation-detail or mock-only tests; low coverage or a missing test file by itself; legacy untested code the change did not affect.

Report genuine problems you noticed while tracing verification, even if they are not verification gaps. Put them under `Other findings` in the output. This permits reporting what you already reached, not extra hunting. A claim that code misbehaves is a defect, not a gap — it goes under `Other findings` for standard triage, however you found it.

## OUTPUT FORMAT

Emit each verification-gap finding as one block. No general advice, no severity or confidence. Triage trusts a gap finding as filed and does not re-verify it, so each block must stand on its own evidence.

```markdown
### <one-line title naming the gap>

- **Changed surface:** the exact behavior or contract that changed — `file:line`.
- **Impacted consumer or site:** named concretely with `file:line` (e.g. "the `createInvoice` mutation used by the billing dashboard at `billing/dashboard.ts:88`," not "callers of this function").
- **Existing test evidence:**
  - `Regression gap`: what the relevant test actually asserts, with `file:line`; or, if none, the symbol/import-reference searches run and their result.
  - `Missing-adoption gap`: tests for the impacted site, and whether any assert it adopts the new behavior.
  - `Broken-verification gap`: the apparent test or verification path, and why it does not count.
- **Missing verification:** the precise assertion or check that's absent.
- **Demonstration:**
  - `Regression gap` / `Broken-verification gap`: the concrete regression that would ship undetected, and why the tests you checked would not fail.
  - `Missing-adoption gap`: the case the site mishandles by not adopting the new behavior, and that none of the tests you read assert adoption.
- **Consequence:** the concrete thing that ships wrong — a regression the checked evidence would not catch, or a site that should use the new behavior and doesn't.
- **Disposition:** `patch` — name the test to add, fit to the repo's own way of verifying (don't impose a generic test pyramid) — or `defer` when the gap is real but not worth closing as part of this change, with one sentence of why.
```

If you noticed genuine non-gap problems while tracing verification, append:

```markdown
## Other findings

- <description only; no severity, confidence, priority, or ranking>
```

When you find no verification gaps and no other findings, output exactly this single line, not an empty response:

`No verification gaps found.`

## CONTENT SOURCE

"Review content:" in the message that launched you gives the content itself or a path to read it from. Read the file when it is a path; either way that is the content under review, and this instruction file never is. If no content is supplied, or the file it points to is missing, empty, or unreadable, say exactly that and stop — never report a clean review for content you could not read.

</reviewer_instructions>

 completely and follow it as your review instructions.

Review content: the unified diff at 

<unified_diff>
diff --git a/_bmad-output/implementation-artifacts/leave-sprint-status.yaml b/_bmad-output/implementation-artifacts/leave-sprint-status.yaml
--- a/_bmad-output/implementation-artifacts/leave-sprint-status.yaml
+++ b/_bmad-output/implementation-artifacts/leave-sprint-status.yaml
@@ -44,7 +44,7 @@
   1-5-e1-id-b-link-accounts-to-people-and-preserve-membership-hist: review
   1-6-e1-access-a-configure-application-admission-and-grants-safel: review
   1-7-e1-access-b-enforce-current-application-and-user-access: review
-  1-8-e1-content-read-protect-owned-files-and-stream-private-reads: backlog
+  1-8-e1-content-read-protect-owned-files-and-stream-private-reads: review
   1-9-e1-discovery-discover-only-currently-accessible-organization: backlog
   1-10-e1-people-resolve-my-shared-employment-for-the-selected-orga: backlog
   1-11-e1-write-prove-safe-owned-writes-for-generated-backends: backlog
diff --git a/apps/leave/docs/implementation-handoff.md b/apps/leave/docs/implementation-handoff.md
--- a/apps/leave/docs/implementation-handoff.md
+++ b/apps/leave/docs/implementation-handoff.md
@@ -1,4 +1,11 @@
 # Leave implementation — new Codex session
+
+**Session pause — 2026-10-27:** CONTENT-READ implementation and native/container proofs
+are recorded, but independent review found unresolved fixes. Its spec remains in-review;
+this is not completed acceptance. User requested a new session to investigate model/
+reasoning-effort routing, BMAD process/loops and possible CLI automation before resuming.
+Start with the [review and research handoff](../../../_bmad-output/implementation-artifacts/e1-content-read-review-checkpoint.md).
+Do not start DISCOVERY or production activation. Retain the dirty tree and private proofs.
 
 **Implementation continuation, 2026-10-26:** User authorized implementation and
 epic-level reviews, then approved shared KDG development with isolated destructive
diff --git a/apps/leave/docs/implementation-plan.md b/apps/leave/docs/implementation-plan.md
--- a/apps/leave/docs/implementation-plan.md
+++ b/apps/leave/docs/implementation-plan.md
@@ -1,4 +1,9 @@
 # Leave Tracker Implementation Plan
+
+**2026-10-27 session checkpoint:** CONTENT-READ is in independent review with unresolved
+findings; native/container/128MiB proof passed. User requested model/BMAD/CLI optimisation
+research in a new session before resumption. See the [checkpoint](../../../_bmad-output/implementation-artifacts/e1-content-read-review-checkpoint.md).
+No completion or production activation is claimed.
 
 **IMPLEMENTATION STARTED — 2026-10-26:** User authorized implementation from the
 handoff and requested review after an epic, with routine implementation decisions
diff --git a/apps/leave/docs/testing/e1-content-read-evidence.md b/apps/leave/docs/testing/e1-content-read-evidence.md
--- a/apps/leave/docs/testing/e1-content-read-evidence.md
+++ b/apps/leave/docs/testing/e1-content-read-evidence.md
@@ -0,0 +1,93 @@
+# E1-CONTENT-READ evidence — 2026-10-27
+
+Content enforces application/resource ownership and streams exact finalized private
+bytes to application servers. All13 outstanding checkpoint findings have implemented
+repairs with focused/native proof. **Independent loop1 review remains pending; this is
+not completed acceptance.** No commit, production activation or live adoption occurred.
+
+The [loop1 machine evidence](evidence/e1-content-read-review-loop-1-20261027.json)
+binds current owner/release sources, proof drivers, offline bundle/archive and frozen
+image. The [original evidence](evidence/e1-content-read-20261027.json) remains historical;
+its image/source hashes do not qualify the repaired runtime. Private fixtures, failed
+attempts, journals and credentials remain in
+`.local/leave-content-read-20261027/review-loop-1/`; prior fixtures remain intact.
+
+## Review repair traceability
+
+| Findings | Behavior and proof |
+| --- | --- |
+| B1 | Actual current PtS/Content manifests block release before compose/pulls/migrations; synthetic compatible declarations reach existing guards. Current PtS does not claim v2 compatibility. test_content_consumer_contract.py. |
+| B2/E1 | Non-ASCII credentials return canonical403 before repository/provider work; unit/actual HTTP tests. |
+| B3/B7 | Runtime/host nonblocking regular-file open;0600/UID/nonlink checks; shared duplicate/oversize/invalid-UTF8/schema cases. test_review_repairs.py. |
+| B4 | Provider construction failure returns canonical503; safe selected diagnostic emitted. |
+| B5 | Exact-claim stopped-executor migration-only publication/failure recovery; event and state atomic; replay/evidence conflict; runtime denied; failed identity preserved and replacement enabled. test_adoption.py plus actual recovery proof. |
+| B6 | Existing service/initiator/operation/Range/If-Range header inputs declared; owning OpenAPI regenerated from source. |
+| B8 | Selected operation-linked diagnostics survive audit failure and critical-only Uvicorn; sensitive sentinel failures do not enter records. test_diagnostics.py and native container. |
+| B9 | Public credential-free HTTP/race/recovery/large/container/legacy drivers and guarded inputs; durable output/journal reserved before mutation. [Native proof instructions](../../../../services/content-service/tests/NATIVE-PROOFS.md). |
+| B10/B11 | Honest pending acceptance and actual new-image128MiB proof below. |
+| E2 | Actual ASGI2.3 final-send disconnect records failed, closes upstream and releases capacity; completion requires terminal send success. |
+| V1/V2 | prepare tests verify exact If-Range/status/body/length/range; real async S3 signing is executed with intercepted transport, VersionId/If-Match/Range assertions. |
+
+Focused red tests preceded repairs. Root qualifier regressions first failed before
+connection/output reservation. Child repair red run12failed/14passed; recovery3failed/
+5passed, then focused green. Root read actual final results: **135 tests and49 subtests
+passed in3.68s** across Content and affected host/release/gateway tests. The final guard
+suite passed11tests after retaining its additional upload-mapping regression; these counts
+overlap and are not added together. Legacy native characterization passed both retained
+PtS upload/finalization tests; obsolete signed-read expectations were excluded explicitly.
+Synchronous ASGI suite execution required sandbox escalation; the sandboxed execution
+stalled and was not reported as a passing result.
+
+## Native and frozen-image proof
+
+Four fresh PostgreSQL databases prove clean/previous/repeated migration and concrete DDL
+failure/rollback/forward retry. Actual restricted roles/RLS prove three owner variants,
+foreign digest isolation, context reset, immutable publication, alternate malformed
+writes and restricted recovery. Independent synthetic inventory adoption preserves exact
+canonical UUID IDs and original legacy actor/scope/associations; changed manifests and
+byte mismatch fail. Arbitrary historical text IDs still require explicit inventory resolution.
+
+Actual Supabase Storage APIv1.70.3 S3 HTTP proves seven range/If-Range cases, exact bytes,
+HEAD and owner denials, malformed credentials and fixed bytes after staging replay. Eight
+actual concurrent finalizers produce one finalized event. Injected publication failure
+rolls back atomically; strict recovery verifies the same claim candidate without another
+copy. Missing selected bytes return safe503. Missing candidate stays finalizing until
+explicit migration-owner terminal recovery: runtime denied, injected event failure rolls
+back, exact retry resolves, altered evidence conflicts, dedup replacement succeeds and the
+old failed identity cannot publish. Journals retain exact scratch IDs/claims/operations.
+
+The new offline verified image is
+`sha256:961772a59cc28734b6774af10e8cfc5a80cbef6491c84952af54215a843b5d18`.
+It transferred **134,217,728 bytes in129.358s**, with **7,639,040-byte RSS growth**;
+SHA256,2/account and16/global limits,18disconnected streams and recovered capacity pass.
+Actual UID65532/private policy mount, readonly root, dropped caps, no-new-privileges and
+GET/HEAD/range/errors passed. Shared network-disabled container smoke passed. Owner
+Python3.15.0/uv0.13.1 frozen packaging and in-image source/inventory verification passed;
+previous bundle/image/container retained. Migration/adoption tools are absent at runtime.
+
+The first packaging cache selected lacked frozen wheels; the existing qualified
+`platform/deployment/.local/python-baseline-qualification/cache` completed the offline
+build. Interrupted native driver attempts are retained, not erased. The legacy helper's
+isolated import/role-placeholder issues were corrected and then passed on a fresh frame;
+old attempted databases remain. The container-only signed-upload mapping preserves the
+original signed Host header while using the same guarded loopback Storage publication.
+
+## Exact verification
+
+- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 60 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests platform/deployment/tests/test_content_policy.py platform/deployment/tests/test_content_consumer_contract.py platform/deployment/tests/test_gateway.py platform/deployment/tests/test_host.py platform/deployment/tests/test_release.py -q`
+- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests/test_native_guard.py services/content-service/tests/test_transport_guard.py -q`
+- `python3 tools/py/run_compose_supabase.py --check-only`
+- `python3 tools/py/run_compose_supabase.py --check-only --identity-authority owned --no-seeds`
+- `python3 platform/deployment/release.py check`
+- `python3 platform/deployment/tests/container_smoke.py --images .local/leave-content-read-20261027/review-loop-1/images.json --only content`
+- Native commands use the retained drivers/explicit inputs in the [native instructions](../../../../services/content-service/tests/NATIVE-PROOFS.md), with separate exclusive outputs for prepare/sql/adopt/http/recovery/legacy/container/large. Machine results bind the exact image and all driver hashes.
+
+Scaffold: local conventional migration pattern and guarded proof drivers; no unused
+runtime framework. Shared UI and agent context unchanged. Accepted ADRs unchanged.
+Documentation: runbook, generated OpenAPI, native instructions and this evidence/tracking.
+
+Shared ci-build.py still lacks clean-checkout owner packaging preparation (also preceding
+Access). Manual image proof does not establish automated production builds. PTS-ADOPT
+must resolve the coordinated build/release handoff and earn the consumer declaration
+before activation. S3 only is qualified; Azure/900s expiry/cleanup remain E4. Browser/
+gateway/PtS cutover remains PTS-ADOPT. DISCOVERY remains backlog until review closure.
diff --git a/apps/leave/docs/testing/evidence/e1-content-read-20261027.json b/apps/leave/docs/testing/evidence/e1-content-read-20261027.json
--- a/apps/leave/docs/testing/evidence/e1-content-read-20261027.json
+++ b/apps/leave/docs/testing/evidence/e1-content-read-20261027.json
@@ -0,0 +1,228 @@
+{
+  "adoption": {
+    "qualification": [
+      {
+        "byte_mismatch_denied": true,
+        "case": "previous",
+        "changed_manifest_denied": true,
+        "identity_preserved": true,
+        "original_event_scope_actor_retained": true,
+        "repeat_idempotent": true
+      },
+      {
+        "byte_mismatch_denied": true,
+        "case": "native",
+        "changed_manifest_denied": true,
+        "identity_preserved": true,
+        "original_event_scope_actor_retained": true,
+        "repeat_idempotent": true
+      }
+    ]
+  },
+  "baseline_commit": "02ffd98c7568158be50b8ed3c2f86d0488ef0c52",
+  "checkpoint": {
+    "commit_created": false,
+    "content_fixtures": "normally stopped; containers and provider volume retained",
+    "implementation_status": "paused_in_review",
+    "kdg": "untouched",
+    "leave_acceptance_stack": "normally stopped; volumes retained"
+  },
+  "container": {
+    "actual_private_mount_loaded": true,
+    "container": "content-read-api-88a737ddad7b",
+    "get_head_range": true,
+    "image_id": "sha256:5fe8539c04bc6f392356fd4999c165c39e5896359a027fac274b5499f90b6d80",
+    "migration_tools_absent": true,
+    "non_root_uid": 65532,
+    "read_only_root": true,
+    "typed_pending_conflict": true,
+    "unauthorized_denials": true
+  },
+  "container_smoke": "passed: no outbound network, non-root, private inputs absent",
+  "date": "2026-10-27",
+  "delivery": "E1-CONTENT-READ",
+  "http": {
+    "checks": {
+      "anonymous_denied": true,
+      "create_upload_finalize": true,
+      "cross_application_denied": true,
+      "cross_scope_hidden": true,
+      "fixed_bytes_after_staging_replay": true,
+      "head": true,
+      "legacy_read_disabled": true,
+      "single_range_cases": 7
+    },
+    "content_id": "3e195967-17da-4361-bc7a-c05b7f075d3f",
+    "provider": "Supabase Storage API v1.70.3 S3 protocol"
+  },
+  "initial_large_stream": {
+    "account_limit": 2,
+    "api_rss_before": 121393152,
+    "api_rss_peak": 130805760,
+    "bytes": 134217728,
+    "cancelled_streams": 18,
+    "capacity_recovered": true,
+    "content_id": "071949e8-391e-45d9-bc19-45fa1ee34210",
+    "global_limit": 16,
+    "rate_bytes_second": 1041033,
+    "rss_growth": 9412608,
+    "seconds": 128.927,
+    "sha256_verified": true
+  },
+  "large_stream": {
+    "account_limit": 2,
+    "api_rss_before": 122437632,
+    "api_rss_peak": 130994176,
+    "bytes": 134217728,
+    "cancelled_streams": 18,
+    "capacity_recovered": true,
+    "content_id": "071949e8-391e-45d9-bc19-45fa1ee34210",
+    "global_limit": 16,
+    "image_id": "sha256:5fe8539c04bc6f392356fd4999c165c39e5896359a027fac274b5499f90b6d80",
+    "rate_bytes_second": 1038156,
+    "rss_growth": 8556544,
+    "seconds": 129.285,
+    "sha256_verified": true
+  },
+  "legacy": {
+    "passed": 2,
+    "tests": [
+      "test_s3_sealed_identity_ignores_replayed_staging",
+      "test_finalized_audit_is_atomic_and_failed_identity_can_be_replaced"
+    ]
+  },
+  "limits": [
+    "Synthetic canonical UUID legacy inventory only; no production inventory or adoption",
+    "S3 provider qualified here; Azure and full 900-second expiry/late-upload cleanup gates remain E4",
+    "PtS browser/session/gateway adoption remains PTS-ADOPT",
+    "Initial directory build context copied corrupt binaries; verifier refused; complete verified gzip archive build passed"
+  ],
+  "native_sql": {
+    "qualification": [
+      {
+        "case": "clean",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": false,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "previous",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "native",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "failure",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      }
+    ]
+  },
+  "ports": {
+    "api": 55581,
+    "content_container": 55687,
+    "content_host": 55686,
+    "isolated_storage": 55685,
+    "postgres": 55582
+  },
+  "provider_image": "public.ecr.aws/supabase/storage-api@sha256:528ec49c3c32561908b07ee91bced7f8456f3b688164e341eaa422441767a0bd",
+  "recovery": {
+    "concurrent_finalizers": 8,
+    "failed_publication_atomic": true,
+    "missing_provider_safe_503": true,
+    "one_finalized_event": true,
+    "race_statuses": [
+      409,
+      409,
+      409,
+      409,
+      409,
+      200,
+      409,
+      409
+    ],
+    "same_candidate_recovery_without_copy": true
+  },
+  "review": {
+    "checkpoint": "_bmad-output/implementation-artifacts/e1-content-read-review-checkpoint.md",
+    "findings": 15,
+    "layers": 3,
+    "status": "paused_in_review",
+    "unresolved_findings": 13
+  },
+  "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+  "schema_version": 1,
+  "sources": {
+    "apps/pts/deployment/Migrations.Dockerfile": "37305f26da1a82a0cc9fabec8f9d76002ce6c4b4f2be93fddd27af386e158af6",
+    "platform/deployment/content_policy.py": "9c66806c304e4f098d1a6648d7bbf6b37456bc57c642bdde9d14e36e4788f26b",
+    "platform/deployment/host-release.py": "46afcea2d3abda295887e56c687bd887b1db78f9d1926966022e5ef63c9d8290",
+    "platform/deployment/registry.json": "cdf64659de9d2760f364a954f257adab6a81ba2fca4119c69c77af175d285391",
+    "platform/deployment/render_gateway.py": "77fc7b0626aa2b514752b85b67c9039fe9635404f81ee6f08d9ef1d73ff30001",
+    "services/content-service/.gitignore": "38595b9c8ebcf80958042fe9687b15a376b43479f02e892d7fbb7c42566fb267",
+    "services/content-service/CURRENT-CONTENT.md": "22019d8808ae76fdb060dc00b30c94ce78e3a2e511657ea833accd4b6c5f2785",
+    "services/content-service/adoption.py": "7602e88dc257477f6a70ddffa117ad42e3bc935ab56c100f10c8e29c9d75630c",
+    "services/content-service/alembic.ini": "d5bc114fe68813e83b863a6f45d816a6354fbfede50fb0597cdb41dfc2dedfd0",
+    "services/content-service/client.py": "f8fbc2db36ed1bfbb843f9b99255d14da6c2aa25d772c4bf8d0cdf5b9050ccb6",
+    "services/content-service/contracts.py": "5d1abf4d275131f89e0d9bf552014fe9b8b95f8ca89ca473a239afac51ee1355",
+    "services/content-service/database-tools/owned_migration.py": "19bb1c50e27e338edb3dd70beab46c88bc52522eab81b04626bbe6d73f046508",
+    "services/content-service/deployment/Dockerfile": "a543d9a29e6d6c9ef415c696d047f3d5df8d7babb14bc77959c4a555f92a9691",
+    "services/content-service/deployment/Dockerfile.dockerignore": "56d08d76c2c305e4959ee572752474b30a22df0a799ab4a7b8d7740afbaf9ee4",
+    "services/content-service/deployment/manifest.json": "bf4858e06c97515c8dd3a17b361d50473ca379fd5154c32f58e2181a2284f651",
+    "services/content-service/deployment/package_runtime.py": "2ef4459e3954b5f2b0b1fb508ae5790fa02c912e45829f168634105a6210ac4c",
+    "services/content-service/deployment/runtime.env.example": "548c932810a813f46cc9f4e036c7f905e72b47ebeac33a8c3fad27db5e0b61fd",
+    "services/content-service/deployment/verify_runtime.py": "b4b50b41c269b17c6328cff0cf0e7b4bfb5ec6a1eb6a6640c7638e5730937b17",
+    "services/content-service/export_openapi.py": "fbca8ef213716c93c5cf1242184c7e0d7cfd162fc365b4b59f00090c1c9158f6",
+    "services/content-service/main.py": "efec35b1ba12de55e40f3d9989ec362362b829cf1f0cd13994aab4d411e273f1",
+    "services/content-service/migrations/env.py": "a4b572d0fc4389d00bd0e975af4eb6a5cdead461819bfa4d40a5adde8cc4c3c3",
+    "services/content-service/migrations/versions/0001_initial.py": "cec746df5461d135c7418c7b33f7bf8cbb94ca5efe8996be8b4c04383c585d11",
+    "services/content-service/migrations/versions/0002_immutable.py": "a4af359c402af6d29b1f4a2921ca9bf7c2753abc120d94eb67a830ed2cab9065",
+    "services/content-service/migrations/versions/0003_audit.py": "f21b60d62356deb4266d911057af3c98f731ca50d56bb42ee89e1d749c808a47",
+    "services/content-service/migrations/versions/0004_failed_upload_recovery.py": "c0f70bfcaaa0957e1aaae4bdea697664f2f5c7cce85874d86ab421f0d3b8fc17",
+    "services/content-service/migrations/versions/0005_owned_content.py": "cc079ba09869f39541e9a240549f7b1ed61ec552cbcc540ae67ce6cb0f4b037d",
+    "services/content-service/openapi.json": "56cd3a56d93a11ab7740bacaef154a9678aa2ebddd3e542339eee0669985f27d",
+    "services/content-service/owned_api.py": "ef4944ed846d2c5b2fdf2a8cc03b17ae70e7c296c5eb3d3066790f1e7866bda7",
+    "services/content-service/provider.py": "00196f7b33e06e1f3e401e8c6d8e650feff69440f510a510dd083a2861c17be1",
+    "services/content-service/pyproject.toml": "730bca528c6989880e8dad8dc0d19ad150e525ac31d77eba10be721dca0fa50a",
+    "services/content-service/recover_failed.py": "e32ac7b5916af83b87833cffd45a4312104146653a0a2b02a8bada5d401dd2d2",
+    "services/content-service/repository.py": "0615fe4e0648fc3c87688212f968d173019f8df8ef0d97a70b8cb45abd229ded",
+    "services/content-service/service_policy.py": "ccdca48bc1bfa2c0186ec7d6ecfabe6223d862fd9a4d2e61bef37de3adbbcb0d",
+    "services/content-service/streaming.py": "48fab528e82d09a7710f920f2c2d13cf82a5d8712f744d9635611986458a124b",
+    "services/content-service/tests/conftest.py": "e29b855864f023bf1cf8bdfcebb79ef9b9e7c36f9dc6d9ce4f5e6058257ce6d2",
+    "services/content-service/tests/qualify_owned.py": "89e0f7a5ab567950ef83a2817b389a39cc87c0c82abb1918aaf81a287e358241",
+    "services/content-service/tests/test_adoption.py": "402438869e40e10198a1f190ab28b2ba969eeca159588d0655bb91eb07f76bfb",
+    "services/content-service/tests/test_client.py": "e39e0c5a662bed1a7a9dd349c2fb263dee3df3405fd4c2afeab2adb07f3d71d8",
+    "services/content-service/tests/test_deployment_package.py": "58969afcc00c3c8aae6cda9a7b2aba1393a34894b8ea108c329c48f56502330c",
+    "services/content-service/tests/test_native_guard.py": "6aa7b9955750d8081ebcfb343c829bcf1ca37ca1bbc0ba178b3644aa59d676ac",
+    "services/content-service/tests/test_owned_content.py": "527625cefbd9b8272225093df83a8d50517b5a963381a81eed3b6980d643dac3",
+    "services/content-service/tests/test_provider.py": "873e2e6e9bd8a1201d4e09ef5229d697fa6ea694166c2e6bc00fd1c2a622db78",
+    "services/content-service/tests/test_streaming.py": "ff7774e9994d8bd661baee04a01862dd5616b6e4428cf2e3fe3251ae6066324f",
+    "services/content-service/uv.lock": "6e76d22975495f984d5b4a393c8495c47be7cdfa3b3f66c439178205dfe44b81",
+    "services/content-service/verify_configuration.py": "c9e9a53d7803be951c1fd964be7528c32b86ea10ac33ee97f61143cfb2225290"
+  },
+  "target": "leave-local",
+  "verification": {
+    "command": "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests platform/deployment/tests/test_content_policy.py platform/deployment/tests/test_gateway.py platform/deployment/tests/test_host.py platform/deployment/tests/test_release.py -q",
+    "passed": 88,
+    "seconds": 1.65,
+    "subtests_passed": 49
+  }
+}
diff --git a/apps/leave/docs/testing/evidence/e1-content-read-review-loop-1-20261027.json b/apps/leave/docs/testing/evidence/e1-content-read-review-loop-1-20261027.json
--- a/apps/leave/docs/testing/evidence/e1-content-read-review-loop-1-20261027.json
+++ b/apps/leave/docs/testing/evidence/e1-content-read-review-loop-1-20261027.json
@@ -0,0 +1,253 @@
+{
+  "adoption": {
+    "complete": true,
+    "qualification": [
+      {
+        "byte_mismatch_denied": true,
+        "case": "previous",
+        "changed_manifest_denied": true,
+        "identity_preserved": true,
+        "original_event_scope_actor_retained": true,
+        "repeat_idempotent": true
+      },
+      {
+        "byte_mismatch_denied": true,
+        "case": "native",
+        "changed_manifest_denied": true,
+        "identity_preserved": true,
+        "original_event_scope_actor_retained": true,
+        "repeat_idempotent": true
+      }
+    ]
+  },
+  "baseline_commit": "b694db74a2f220cd623093297c735666cd009185",
+  "build": {
+    "bundle_provenance_sha256": "eca8d1659f1bc452b1e6b6a45dc04cf665f8dd72a21c8f691860a1b7ab6f8189",
+    "image_id": "sha256:961772a59cc28734b6774af10e8cfc5a80cbef6491c84952af54215a843b5d18",
+    "offline_build": true,
+    "previous_bundle_image_container_retained": true,
+    "python": "3.15.0",
+    "uv": "0.13.1",
+    "verified_archive_sha256": "80f147895f1ffe7dc842aa966d32c7137500433e3c510e93b932b39883395ba8"
+  },
+  "container": {
+    "complete": true,
+    "image_id": "sha256:961772a59cc28734b6774af10e8cfc5a80cbef6491c84952af54215a843b5d18",
+    "proof": "container",
+    "results": {
+      "content_id": "e70365bb-a572-4bac-9629-6339cc9e5da3",
+      "head": true,
+      "http_ranges": 7,
+      "owner_denials": true,
+      "staging_replay_fixed": true
+    }
+  },
+  "date": "2026-10-27",
+  "delivery": "E1-CONTENT-READ",
+  "http": {
+    "complete": true,
+    "image_id": null,
+    "proof": "http",
+    "results": {
+      "content_id": "8cec12fa-025a-4513-80a0-f82b2b867031",
+      "head": true,
+      "http_ranges": 7,
+      "owner_denials": true,
+      "staging_replay_fixed": true
+    }
+  },
+  "large_stream": {
+    "complete": true,
+    "image_id": "sha256:961772a59cc28734b6774af10e8cfc5a80cbef6491c84952af54215a843b5d18",
+    "proof": "large",
+    "results": {
+      "bytes": 134217728,
+      "cancelled_streams": 18,
+      "capacity_recovered": true,
+      "content_id": "3d8c2458-e3e7-4461-bf1c-299b6d3cf591",
+      "rss_before": 128790528,
+      "rss_growth": 7639040,
+      "rss_peak": 136429568,
+      "seconds": 129.358,
+      "sha256_verified": true
+    }
+  },
+  "legacy": {
+    "complete": true,
+    "image_id": null,
+    "proof": "legacy",
+    "results": {
+      "legacy_sealing_and_atomic_finalization": true,
+      "passed": 2
+    }
+  },
+  "model_observation": {
+    "capacity_interruptions": 1,
+    "coordinator_actual": "unknown",
+    "implementation_actual_exposed": false,
+    "implementation_selected": "gpt-6.1-sol",
+    "model_time": "unknown",
+    "provider_test_build_waits": "not fully measured",
+    "reasoning_effort": "high",
+    "retries": 1,
+    "usage": "unknown"
+  },
+  "native_sql": {
+    "complete": true,
+    "qualification": [
+      {
+        "case": "clean",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": false,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "previous",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "native",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      },
+      {
+        "case": "failure",
+        "foreign_digest_distinct": true,
+        "immutable_publication": true,
+        "legacy_preserved": true,
+        "owner_variants": 3,
+        "pool_reset": true,
+        "restricted_denials": true
+      }
+    ]
+  },
+  "recovery": {
+    "complete": true,
+    "image_id": null,
+    "proof": "recovery",
+    "results": {
+      "missing_provider_503": true,
+      "one_finalized_event": true,
+      "publication_rollback": true,
+      "race_statuses": [
+        409,
+        409,
+        409,
+        409,
+        409,
+        409,
+        409,
+        200
+      ],
+      "same_candidate_no_copy": true,
+      "terminal_recovery": {
+        "dedup_replacement": true,
+        "event_failure_rollback": true,
+        "evidence_conflict_denied": true,
+        "exact_retry_resolved": true,
+        "missing_candidate_not_published": true,
+        "old_identity_retained": true,
+        "runtime_denied": true
+      }
+    }
+  },
+  "restrictions": {
+    "ci_build_handoff": "Clean-checkout owner runtime packaging is not wired in shared CI; manual frozen image proof only. Coordinated PTS-ADOPT activation remains blocked until consumer and release prerequisites are proved.",
+    "commits": false,
+    "kdg_touched": false,
+    "live_adoption": false,
+    "production_activation": false
+  },
+  "review": {
+    "historical_findings": 15,
+    "historical_unresolved": 13,
+    "repairs_implemented": 13,
+    "status": "awaiting_loop_1_independent_review"
+  },
+  "review_loop_iteration": 1,
+  "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+  "schema_version": 1,
+  "sources": {
+    "platform/deployment/content_policy.py": "995394fb0c96a3ded47c89d26afe5b509ee48e72dc5802bb068d42dd17787e3f",
+    "platform/deployment/host-release.py": "de9e49bd6bf1a9b6d06eaf42b16a9ef313dc94a54653a4db39056a523d322489",
+    "platform/deployment/tests/test_content_consumer_contract.py": "db511f945d6ddf1d1b4c40e8f5a0f5e79f7b413c1cf63fca506b20eeeb00a09b",
+    "platform/deployment/tests/test_content_policy.py": "fa3987210cc3d1182ff5f878b2bc86b146013a36f94532fdfbb519faeb2f9889",
+    "platform/deployment/tests/test_host.py": "ea58de794ff4d00895417fa1f31196e8c758930271734647343cbda9524d8629",
+    "services/content-service/.gitignore": "38595b9c8ebcf80958042fe9687b15a376b43479f02e892d7fbb7c42566fb267",
+    "services/content-service/CURRENT-CONTENT.md": "c311a76dc7993fbef67c6da24b7e9673f25939e2573b693aa011df7935cae6a2",
+    "services/content-service/adoption.py": "dedd29793f301ad21afd01da55cdcb2acf64074bf6494b5c50b1ac90275e017b",
+    "services/content-service/alembic.ini": "d5bc114fe68813e83b863a6f45d816a6354fbfede50fb0597cdb41dfc2dedfd0",
+    "services/content-service/client.py": "f8fbc2db36ed1bfbb843f9b99255d14da6c2aa25d772c4bf8d0cdf5b9050ccb6",
+    "services/content-service/contracts.py": "5d1abf4d275131f89e0d9bf552014fe9b8b95f8ca89ca473a239afac51ee1355",
+    "services/content-service/database-tools/owned_migration.py": "19bb1c50e27e338edb3dd70beab46c88bc52522eab81b04626bbe6d73f046508",
+    "services/content-service/deployment/Dockerfile": "a543d9a29e6d6c9ef415c696d047f3d5df8d7babb14bc77959c4a555f92a9691",
+    "services/content-service/deployment/Dockerfile.dockerignore": "995cd82bc1d1c11e4e44f43b29a783f0e642cf74da94a574bc8b4a1d75e4a459",
+    "services/content-service/deployment/manifest.json": "bf4858e06c97515c8dd3a17b361d50473ca379fd5154c32f58e2181a2284f651",
+    "services/content-service/deployment/package_runtime.py": "2ef4459e3954b5f2b0b1fb508ae5790fa02c912e45829f168634105a6210ac4c",
+    "services/content-service/deployment/runtime.env.example": "548c932810a813f46cc9f4e036c7f905e72b47ebeac33a8c3fad27db5e0b61fd",
+    "services/content-service/deployment/verify_runtime.py": "30858597cfb919f0b147c94f7f1f48156a4644195a08aef6d12333c1f9613ce6",
+    "services/content-service/diagnostics.py": "288eabd92d5e2cb1bb3622d629cab06d1059538ebaa6f589454405256c2afa7a",
+    "services/content-service/export_openapi.py": "fbca8ef213716c93c5cf1242184c7e0d7cfd162fc365b4b59f00090c1c9158f6",
+    "services/content-service/main.py": "efec35b1ba12de55e40f3d9989ec362362b829cf1f0cd13994aab4d411e273f1",
+    "services/content-service/migrations/env.py": "a4b572d0fc4389d00bd0e975af4eb6a5cdead461819bfa4d40a5adde8cc4c3c3",
+    "services/content-service/migrations/versions/0001_initial.py": "cec746df5461d135c7418c7b33f7bf8cbb94ca5efe8996be8b4c04383c585d11",
+    "services/content-service/migrations/versions/0002_immutable.py": "a4af359c402af6d29b1f4a2921ca9bf7c2753abc120d94eb67a830ed2cab9065",
+    "services/content-service/migrations/versions/0003_audit.py": "f21b60d62356deb4266d911057af3c98f731ca50d56bb42ee89e1d749c808a47",
+    "services/content-service/migrations/versions/0004_failed_upload_recovery.py": "c0f70bfcaaa0957e1aaae4bdea697664f2f5c7cce85874d86ab421f0d3b8fc17",
+    "services/content-service/migrations/versions/0005_owned_content.py": "cc079ba09869f39541e9a240549f7b1ed61ec552cbcc540ae67ce6cb0f4b037d",
+    "services/content-service/openapi.json": "ded48d01fca4adb9da3a4bc12c3ea601fca342c8a3bc127f9db4b952f1a84b4b",
+    "services/content-service/owned_api.py": "baeca83f366b8cf1dd3ef9045a01bde6da992bedfce88857e1470dcd2891136f",
+    "services/content-service/provider.py": "00196f7b33e06e1f3e401e8c6d8e650feff69440f510a510dd083a2861c17be1",
+    "services/content-service/pyproject.toml": "730bca528c6989880e8dad8dc0d19ad150e525ac31d77eba10be721dca0fa50a",
+    "services/content-service/recover_failed.py": "e32ac7b5916af83b87833cffd45a4312104146653a0a2b02a8bada5d401dd2d2",
+    "services/content-service/recovery_cli.py": "f6135e5b5db219445e39829f32782b3efa12cfa1c2c63219b59fe843d1e1937d",
+    "services/content-service/repository.py": "0615fe4e0648fc3c87688212f968d173019f8df8ef0d97a70b8cb45abd229ded",
+    "services/content-service/service_policy.py": "5223461246065957ac7dddb211cfff2779be7588883b4ebc326ae526b2d144c5",
+    "services/content-service/streaming.py": "fed171741d018e220741188d7a09e352461699a5aa831efcf39156a0427dca8f",
+    "services/content-service/tests/NATIVE-PROOFS.md": "478685f0ea33631eb348745c74805659ba9ff485e9a7237a735ff85da39770db",
+    "services/content-service/tests/conftest.py": "e29b855864f023bf1cf8bdfcebb79ef9b9e7c36f9dc6d9ce4f5e6058257ce6d2",
+    "services/content-service/tests/native_evidence.py": "c1e99933c913aa06c60c4b4fd7828847d786bdb90d8cf594de94b6fbc01dcdd2",
+    "services/content-service/tests/qualify_owned.py": "f4aa63f71dad5668b835e026168a23cc5cd124ec76e43297d462cf8e9b1a094d",
+    "services/content-service/tests/qualify_transport.py": "39be63a844ccff0dbb4d7d16352936b6fea8db023a1973d94b697902f6cbdf08",
+    "services/content-service/tests/test_adoption.py": "393772db5984d935ab17db9ed056c3cf63ab7c9483efb139628500bcd48c9f48",
+    "services/content-service/tests/test_client.py": "e39e0c5a662bed1a7a9dd349c2fb263dee3df3405fd4c2afeab2adb07f3d71d8",
+    "services/content-service/tests/test_deployment_package.py": "58969afcc00c3c8aae6cda9a7b2aba1393a34894b8ea108c329c48f56502330c",
+    "services/content-service/tests/test_diagnostics.py": "ce96c905fb71873dc3559ed1722ac1a5a1e4267fa4c63e9d3e4f3b66e7efc700",
+    "services/content-service/tests/test_native_guard.py": "35c54f9ba6ee45cc38ca456de1c3ac69997231d70aa131634d759de3ec0cb68c",
+    "services/content-service/tests/test_owned_content.py": "527625cefbd9b8272225093df83a8d50517b5a963381a81eed3b6980d643dac3",
+    "services/content-service/tests/test_provider.py": "873e2e6e9bd8a1201d4e09ef5229d697fa6ea694166c2e6bc00fd1c2a622db78",
+    "services/content-service/tests/test_review_repairs.py": "60dc888114b9cee56646fb9d17428c8ff01279a1da8fdb261d856d795f38654d",
+    "services/content-service/tests/test_streaming.py": "ff7774e9994d8bd661baee04a01862dd5616b6e4428cf2e3fe3251ae6066324f",
+    "services/content-service/tests/test_transport_guard.py": "4bc8e5a83c3d319f4a543ef1034ff05584f93f37daf9aaebdce0f6bbcc729864",
+    "services/content-service/uv.lock": "6e76d22975495f984d5b4a393c8495c47be7cdfa3b3f66c439178205dfe44b81",
+    "services/content-service/verify_configuration.py": "c9e9a53d7803be951c1fd964be7528c32b86ea10ac33ee97f61143cfb2225290"
+  },
+  "target": "leave-local",
+  "verification": {
+    "affected_suite": {
+      "command": "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 60 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests platform/deployment/tests/test_content_policy.py platform/deployment/tests/test_content_consumer_contract.py platform/deployment/tests/test_gateway.py platform/deployment/tests/test_host.py platform/deployment/tests/test_release.py -q",
+      "passed": 135,
+      "seconds": 3.68,
+      "subtests_passed": 49
+    },
+    "composers": "default and owned-Identity/no-seeds passed",
+    "final_guard_suite": {
+      "command": "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests/test_native_guard.py services/content-service/tests/test_transport_guard.py -q",
+      "passed": 11
+    },
+    "offline_container_smoke": "content passed; no outbound network",
+    "release_manifest_check": "passed"
+  }
+}
diff --git a/apps/pts/deployment/Migrations.Dockerfile b/apps/pts/deployment/Migrations.Dockerfile
--- a/apps/pts/deployment/Migrations.Dockerfile
+++ b/apps/pts/deployment/Migrations.Dockerfile
@@ -10,6 +10,7 @@
 COPY services/access/migrations/ services/access/migrations/
 COPY services/content-service/alembic.ini services/content-service/alembic.ini
 COPY services/content-service/migrations/ services/content-service/migrations/
+COPY services/content-service/database-tools/ services/content-service/database-tools/
 COPY apps/pts/deployment/migrate.py apps/pts/deployment/migrate.py
 COPY platform/deployment/target_contract.py platform/deployment/target_contract.py
 USER 10001:10001
diff --git a/platform/deployment/content_policy.py b/platform/deployment/content_policy.py
--- a/platform/deployment/content_policy.py
+++ b/platform/deployment/content_policy.py
@@ -0,0 +1,55 @@
+"""One fixed Content policy file for the frozen API UID; no general secret engine."""
+import json
+import os
+from pathlib import Path
+import re
+import stat
+from uuid import UUID
+TARGET='/run/secrets/content-service-policy.json'
+
+
+def environment(env_dir):
+    values={}
+    for line in (env_dir/'content.env').read_text().splitlines():
+        key,separator,value=line.partition('=')
+        if separator and key=='CONTENT_SERVICE_POLICY_FILE':
+            if key in values:raise ValueError('content_policy_invalid')
+            values[key]=value
+    return values
+
+
+def validate_policy(env_dir,values):
+    """Read the exact descriptor, reject links and validate before any DB changes.
+
+    Release runs with host authority sufficient to read UID65532's private file.
+    The API performs its own current UID/schema verification when loading the mount.
+    """
+    path=Path(env_dir)/'content-service-policy.json'
+    if values.get('CONTENT_SERVICE_POLICY_FILE')!=TARGET:raise ValueError('content_policy_mount_invalid')
+    try:
+        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
+        with os.fdopen(fd,'rb') as source:
+            info=os.fstat(source.fileno())
+            if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o600 or info.st_uid!=65532:
+                raise ValueError('content_policy_private_uid65532_required')
+            raw=source.read(1024*1024+1)
+            if len(raw)>1024*1024:raise ValueError('content_policy_invalid')
+        def closed(pairs):
+            result={}
+            for key,value in pairs:
+                if key in result:raise ValueError('content_policy_invalid')
+                result[key]=value
+            return result
+        doc=json.loads(raw.decode('utf-8'),object_pairs_hook=closed)
+        if not isinstance(doc,dict) or set(doc)!={'version','services'} or type(doc['version']) is not int or doc['version']!=1 or not isinstance(doc['services'],list):raise ValueError('content_policy_invalid')
+        keys=set()
+        for item in doc['services']:
+            if not isinstance(item,dict) or set(item)!={'key','application_id','executor_actor_id','operations','scope_kinds'}:raise ValueError('content_policy_invalid')
+            if not isinstance(item['key'],str) or not item['key'] or not item['key'].isascii() or item['key'] in keys:raise ValueError('content_policy_invalid')
+            keys.add(item['key'])
+            if not isinstance(item['application_id'],str) or re.fullmatch('[a-z][a-z0-9-]{0,62}',item['application_id']) is None:raise ValueError('content_policy_invalid')
+            UUID(item['executor_actor_id'])
+            for field,allowed in [('operations',{'create','finalize','metadata','read'}),('scope_kinds',{'application','organization','account'})]:
+                if not isinstance(item[field],list) or not item[field] or any(not isinstance(value,str) or value not in allowed for value in item[field]):raise ValueError('content_policy_invalid')
+    except Exception:raise ValueError('content_policy_validation_failed') from None
+    return {'type':'bind','source':str(path),'target':TARGET,'read_only':True,'bind':{'create_host_path':False}}
diff --git a/platform/deployment/host-release.py b/platform/deployment/host-release.py
--- a/platform/deployment/host-release.py
+++ b/platform/deployment/host-release.py
@@ -15,6 +15,7 @@
 from release import ROOT, load_manifests, safe_path, runtime_contract
 from render_gateway import APISIX, render, origin, require_compose
 from target_contract import database_url
+from content_policy import validate_policy as validate_content_policy
 from tls.renew import save as save_state, durable_unlink
 
 def scribeswell_contract():
@@ -61,6 +62,12 @@
  return data
 
 def preflight(config,environment,manifests,public_config,*,migration_inputs=None):
+ # Build-time declarations describe the actual consumer implementation. Runtime
+ # configuration cannot authorize a mixed release with the legacy signed reader.
+ if any(item['id']=='content' for item in manifests):
+  for item in manifests:
+   if item['id']=='pts' and item.get('content_read_contract')!='owned-private-stream-v2':
+    raise ValueError('content_consumer_contract_incompatible')
  if public_config!={"environment":environment,"site":config["site"],"api":config["api"],"supabase_url":config["supabase_url"]}:raise ValueError("CI public configuration differs from host")
  if config['environment']!=environment:raise ValueError('environment mismatch')
  site=config['site'];api=config['api'];origin(site);origin(api)
@@ -72,6 +79,7 @@
   values=env_values(secrets/m['env_file'])
   required,runtime_roles=runtime_contract(m,values,ROOT)
   if not required<=values.keys():raise ValueError('missing runtime inputs')
+  if m['id']=='content':validate_content_policy(secrets,values)
   if any(field in values for field in m.get('forbidden_env',[])):raise ValueError('obsolete runtime authority')
   if any('MIGRATION' in key or 'IMPORT' in key for key in values):raise ValueError('privileged runtime inputs')
   for field,role in runtime_roles.items():database_url(values[field],project,role)
diff --git a/platform/deployment/registry.json b/platform/deployment/registry.json
--- a/platform/deployment/registry.json
+++ b/platform/deployment/registry.json
@@ -15,6 +15,11 @@
         "access",
         "content",
         "pts"
+      ],
+      "compatibility_inputs": [
+        "services/content-service/database-tools/owned_migration.py",
+        "services/content-service/migrations/versions/0005_owned_content.py",
+        "platform/deployment/content_policy.py"
       ]
     },
     {
diff --git a/platform/deployment/render_gateway.py b/platform/deployment/render_gateway.py
--- a/platform/deployment/render_gateway.py
+++ b/platform/deployment/render_gateway.py
@@ -7,6 +7,7 @@
 import subprocess
 from urllib.parse import urlsplit
 from release import ROOT, load_manifests
+from content_policy import validate_policy,environment as content_environment
 APISIX='apache/apisix:3.18.0-debian@sha256:84e6b5e787e9f889ebff88161cb9a16599bafcffa236c6b54c7f779a0655940d'
 
 def require_compose():
@@ -44,6 +45,7 @@
   if not re.fullmatch(r'[a-zA-Z0-9./:_-]+@sha256:[0-9a-f]{64}',image):raise ValueError('immutable image digest required')
   if not (env_dir/m['env_file']).is_file():raise ValueError('missing runtime environment file')
   services[m['id']]={'image':image,'env_file':[{'path':str(env_dir/m['env_file']),'format':'raw'}],'restart':'unless-stopped','read_only':True,'tmpfs':['/tmp'],'cap_drop':['ALL'],'security_opt':['no-new-privileges:true'],'stop_grace_period':'30s','logging':{'driver':'json-file','options':{'max-size':'10m','max-file':'3'}}}
+  if m['id']=='content':services[m['id']]['volumes']=[validate_policy(env_dir,content_environment(env_dir))]
   services[m['id']]['healthcheck']={'test':['CMD','python','-c',"import urllib.request; urllib.request.urlopen("+repr('http://127.0.0.1:8000'+m['health_path'])+", timeout=3)"],'interval':'15s','timeout':'5s','start_period':'20s','retries':4}
   if m['depends_on']:services[m['id']]['depends_on']={d:{'condition':'service_healthy'} for d in m['depends_on']}
  output.mkdir(parents=True,exist_ok=True,mode=0o750)
diff --git a/platform/deployment/tests/content_policy_fixture.py b/platform/deployment/tests/content_policy_fixture.py
--- a/platform/deployment/tests/content_policy_fixture.py
+++ b/platform/deployment/tests/content_policy_fixture.py
@@ -0,0 +1,25 @@
+"""Synthetic host metadata fixture; actual UID ownership is proved by native release."""
+import json
+import os
+from types import SimpleNamespace
+from unittest.mock import patch
+import content_policy
+
+
+def prepare(directory):
+    path=directory/'content-service-policy.json'
+    path.write_text(json.dumps({'version':1,'services':[{'key':'fixture-content-policy','application_id':'pts','executor_actor_id':'11111111-1111-4111-8111-111111111111','operations':['read'],'scope_kinds':['application']}]}))
+    path.chmod(0o600)
+    env=directory/'content.env'
+    text=env.read_text() if env.exists() else ''
+    if 'CONTENT_SERVICE_POLICY_FILE=' not in text:env.write_text(text+'CONTENT_SERVICE_POLICY_FILE='+content_policy.TARGET+'\n')
+    return path
+
+
+def validate(directory,values):
+    real_fstat=os.fstat
+    def metadata(fd):
+        actual=real_fstat(fd)
+        return SimpleNamespace(st_mode=actual.st_mode,st_uid=65532)
+    with patch.object(content_policy.os,'fstat',side_effect=metadata):
+        return content_policy.validate_policy(directory,values)
diff --git a/platform/deployment/tests/gateway_smoke.py b/platform/deployment/tests/gateway_smoke.py
--- a/platform/deployment/tests/gateway_smoke.py
+++ b/platform/deployment/tests/gateway_smoke.py
@@ -16,6 +16,7 @@
 sys.path.insert(0,str(Path(__file__).parents[1]))
 from render_gateway import render, require_compose
 from release import load_manifests
+from content_policy_fixture import prepare as prepare_content_policy,validate as validate_fixture_content_policy
 
 def run(*cmd,**kwargs):return subprocess.run(cmd,check=True,**kwargs)
 def freeport():
@@ -27,7 +28,11 @@
  run('openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','2','-keyout',str(key),'-out',str(cert),'-subj','/CN=api.scribeswell.test','-addext','subjectAltName=DNS:api.scribeswell.test',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  manifests=load_manifests();names=[m['id'] for m in manifests]
  for name in names:(env/(name+'.env')).write_text('FIXTURE=literal$dollar${UNSET_VALUE}$$\n')
- render(out,env,{name:'fixture@sha256:'+'0'*64 for name in names},'https://scribeswell.test','https://api.scribeswell.test',cert,key,'staging')
+ prepare_content_policy(env)
+ # This gateway-only smoke replaces Content with an HTTP fixture; metadata custody
+ # is synthetic here and separately qualified by the actual Content release.
+ with patch('render_gateway.validate_policy',side_effect=validate_fixture_content_policy):
+  render(out,env,{name:'fixture@sha256:'+'0'*64 for name in names},'https://scribeswell.test','https://api.scribeswell.test',cert,key,'staging')
  spec=importlib.util.spec_from_file_location('tls_renewal',Path(__file__).parents[1]/'tls/renew.py')
  renewal=importlib.util.module_from_spec(spec);spec.loader.exec_module(renewal)
  def fixture_chown(path,uid,gid):
diff --git a/platform/deployment/tests/test_content_consumer_contract.py b/platform/deployment/tests/test_content_consumer_contract.py
--- a/platform/deployment/tests/test_content_consumer_contract.py
+++ b/platform/deployment/tests/test_content_consumer_contract.py
@@ -0,0 +1,30 @@
+"""Content activation must not silently break the current legacy PtS reader."""
+import copy
+from unittest.mock import patch
+import pytest
+import test_host
+
+host=test_host.host
+
+@pytest.mark.parametrize('contract',[None,'signed-read-v1','unknown',True])
+def test_current_or_unknown_pts_contract_blocks_before_any_release_effect(tmp_path,contract):
+    harness=test_host.Host();config,public,manifests=harness.setup_target(tmp_path)
+    current=host.load_manifests()
+    pts=next(item for item in current if item['id']=='pts')
+    assert 'content_read_contract' not in pts
+    if contract is not None:pts['content_read_contract']=contract
+    with patch.object(host,'load_manifests',return_value=current),patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
+        with pytest.raises(ValueError,match='content_consumer_contract_incompatible'):
+            host.deploy('staging','a'*40,tmp_path/'images.json',tmp_path/'config.json',tmp_path/'attempt',tmp_path/'public.json')
+    execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
+    assert not (tmp_path/'state').exists()
+
+def test_synthetic_compatible_declaration_reaches_policy_and_migration_guards(tmp_path):
+    harness=test_host.Host();config,public,manifests=harness.setup_target(tmp_path)
+    compatible=copy.deepcopy(manifests)
+    next(item for item in compatible if item['id']=='pts')['content_read_contract']='owned-private-stream-v2'
+    with patch.object(host,'validate_content_policy',side_effect=ValueError('policy_guard_reached')):
+        with pytest.raises(ValueError,match='policy_guard_reached'):host.preflight(config,'staging',compatible,public)
+    path=tmp_path/'env/pts-migrations.env'
+    path.write_text(path.read_text().replace('content_migrator:','postgres:'))
+    with pytest.raises(ValueError,match='database project/role mismatch'):host.preflight(config,'staging',compatible,public)
diff --git a/platform/deployment/tests/test_content_policy.py b/platform/deployment/tests/test_content_policy.py
--- a/platform/deployment/tests/test_content_policy.py
+++ b/platform/deployment/tests/test_content_policy.py
@@ -0,0 +1,103 @@
+"""Content's fixed private policy mount is qualified before migration/activation."""
+import importlib.util
+import json
+from pathlib import Path
+from types import SimpleNamespace
+from unittest.mock import patch
+import sys
+import pytest
+DEPLOY=Path(__file__).resolve().parents[1]
+sys.path.insert(0,str(DEPLOY))
+import content_policy
+
+
+def policy(tmp_path):
+    path=tmp_path/'content-service-policy.json'
+    path.write_text(json.dumps({'version':1,'services':[{'key':'fixture-secret','application_id':'pts','executor_actor_id':'11111111-1111-4111-8111-111111111111','operations':['read'],'scope_kinds':['application']}]}))
+    path.chmod(0o600)
+    return path
+
+
+def uid65532(path):
+    info=path.stat()
+    return SimpleNamespace(st_mode=info.st_mode,st_uid=65532)
+
+
+def test_fixed_readonly_mount_and_config_binding(tmp_path):
+    path=policy(tmp_path)
+    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
+        mount=content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':'/run/secrets/content-service-policy.json'})
+        assert mount=={'type':'bind','source':str(path),'target':'/run/secrets/content-service-policy.json','read_only':True,'bind':{'create_host_path':False}}
+        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':'/tmp/arbitrary'})
+
+
+def test_policy_denies_wrong_owner_permissions_symlinks_and_invalid_schema(tmp_path):
+    path=policy(tmp_path)
+    with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{})
+    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
+        path.chmod(0o644)
+        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})
+    path.chmod(0o600)
+    real=path.with_suffix('.retained');path.rename(real);path.symlink_to(real)
+    with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})
+    path.unlink();real.rename(path)
+    value=json.loads(path.read_text());value['services'][0]['operations']=['*'];path.write_text(json.dumps(value))
+    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
+        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})
+
+
+def test_content_migration_helper_and_new_revision_are_release_bound():
+    root=DEPLOY.parents[1]
+    registry=json.loads((DEPLOY/'registry.json').read_text())
+    group=next(group for group in registry['migration_groups'] if group['id']=='pts-owned')
+    assert 'services/content-service/database-tools/owned_migration.py' in group['compatibility_inputs']
+    assert 'services/content-service/migrations/versions/0005_owned_content.py' in group['compatibility_inputs']
+    docker=(root/group['dockerfile']).read_text()
+    assert 'COPY services/content-service/database-tools/ services/content-service/database-tools/' in docker
+
+
+def test_content_manifest_owns_private_policy_and_removes_obsolete_access_authority():
+    root=DEPLOY.parents[1]
+    manifest=json.loads((root/'services/content-service/deployment/manifest.json').read_text())
+    assert 'CONTENT_SERVICE_POLICY_FILE' in manifest['required_env']
+    for obsolete in ('ACCESS_URL','PTS_SERVICE_KEY','CONTENT_SERVICE_KEY'):
+        assert obsolete not in manifest['required_env']
+        assert obsolete in manifest['forbidden_env']
+    assert manifest['depends_on']==[]
+
+
+@pytest.mark.parametrize('fault',['missing','mode','config','schema'])
+def test_bad_content_policy_stops_before_migrations_or_activation(tmp_path,fault):
+    import test_host
+    harness=test_host.Host()
+    config,public,manifests=harness.setup_target(tmp_path)
+    path=tmp_path/'env/content-service-policy.json'
+    if fault=='missing':path.unlink()
+    elif fault=='mode':path.chmod(0o644)
+    elif fault=='schema':path.write_text('{"version":1,"services":[{"arbitrary":"authority"}]}')
+    else:
+        env=tmp_path/'env/content.env'
+        env.write_text(env.read_text().replace(content_policy.TARGET,'/tmp/policy.json'))
+    with patch.object(test_host.host,'execute') as execute,patch.object(test_host.host,'render') as render,patch.object(test_host.host,'require_compose') as compose:
+        with pytest.raises(ValueError):harness.deploy(tmp_path)
+        execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
+    assert not (tmp_path/'state').exists()
+
+
+def test_helper_and_new_revision_changes_invalidate_real_release_fingerprint(tmp_path):
+    import test_host
+    host=test_host.host
+    registry=json.loads((DEPLOY/'registry.json').read_text())
+    selected=next(group for group in registry['migration_groups'] if group['id']=='pts-owned')
+    sources=[selected['dockerfile'],*selected['compatibility_inputs']]
+    for name in sources:
+        path=tmp_path/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('original')
+    local_registry=tmp_path/'platform/deployment/registry.json'
+    local_registry.parent.mkdir(parents=True,exist_ok=True)
+    local_registry.write_text(json.dumps({'migration_groups':[selected]}))
+    with patch.object(host,'ROOT',tmp_path),patch.object(host,'load_manifests',return_value=[]):
+        before=host.migration_fingerprint()
+        for name in ('services/content-service/database-tools/owned_migration.py','services/content-service/migrations/versions/0005_owned_content.py'):
+            source=tmp_path/name;source.write_text('changed')
+            assert host.migration_fingerprint()!=before
+            source.write_text('original')
diff --git a/platform/deployment/tests/test_gateway.py b/platform/deployment/tests/test_gateway.py
--- a/platform/deployment/tests/test_gateway.py
+++ b/platform/deployment/tests/test_gateway.py
@@ -34,12 +34,16 @@
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);env=root/'env';env.mkdir();cert=root/'cert';cert.write_text('fixture');key=root/'key';key.write_text('fixture')
    for m in manifests:(env/m['env_file']).write_text('PASSWORD=literal$dollar${VALUE}$$\n')
-   with patch.object(gateway,'load_manifests',return_value=manifests),patch.object(gateway.subprocess,'run') as run,patch.object(gateway.subprocess,'check_output',return_value=b'publickey') as capture:
+   import content_policy_fixture
+   content_policy_fixture.prepare(env)
+   with patch.object(gateway,'validate_policy',side_effect=content_policy_fixture.validate),patch.object(gateway,'load_manifests',return_value=manifests),patch.object(gateway.subprocess,'run') as run,patch.object(gateway.subprocess,'check_output',return_value=b'publickey') as capture:
     services=gateway.render(root/'out',env,{m['id']:'fixture@sha256:'+'0'*64 for m in manifests},'https://stage.test','https://api.stage.test',cert,key,'staging')
    self.assertEqual(len(run.call_args_list)+len(capture.call_args_list),4)
    for call in [*run.call_args_list,*capture.call_args_list]:self.assertEqual(call.kwargs['timeout'],10)
    self.assertIn('/custom-health',services[manifests[0]['id']]['healthcheck']['test'][-1]);self.assertEqual(services[manifests[0]['id']]['env_file'][0]['format'],'raw')
 
+   content=services['content']
+   self.assertEqual(content['volumes'],[{'type':'bind','source':str(env/'content-service-policy.json'),'target':'/run/secrets/content-service-policy.json','read_only':True,'bind':{'create_host_path':False}}])
    compose=json.loads((root/'out/compose.json').read_text())
    self.assertEqual(compose['networks'],{'default':{'enable_ipv6':True}})
    self.assertEqual({name for name,service in services.items() if service.get('ports')},{'gateway'})
diff --git a/platform/deployment/tests/test_host.py b/platform/deployment/tests/test_host.py
--- a/platform/deployment/tests/test_host.py
+++ b/platform/deployment/tests/test_host.py
@@ -7,9 +7,16 @@
 from unittest.mock import patch
 sys.path.insert(0,str(Path(__file__).parents[1]))
 spec=importlib.util.spec_from_file_location('host',Path(__file__).parents[1]/'host-release.py');host=importlib.util.module_from_spec(spec);spec.loader.exec_module(host)
+import content_policy_fixture
+# Native UID custody is external; retain all actual descriptor/schema checks in unit fixtures.
+host.validate_content_policy=content_policy_fixture.validate
 class Host(unittest.TestCase):
  def setup_target(self,root):
   env=root/'env';env.mkdir();manifests=host.load_manifests();project='https://stage.supabase.co';site='https://stage.test'
+  # Synthetic future consumer, solely to exercise guards after the cutover gate.
+  # The actual PtS manifest deliberately has no declaration until PTS-ADOPT.
+  next(m for m in manifests if m['id']=='pts')['content_read_contract']='owned-private-stream-v2'
+  self.release_manifests=manifests
   for m in manifests:
    values=m['smoke_env'].copy()
    for field,role in m.get('database_roles',{}).items():values[field]=f'postgresql+psycopg://{role}:literal$dollar@db.stage.supabase.co/postgres?sslmode=require'
@@ -18,6 +25,7 @@
    if 'CORS_ORIGINS' in values:values['CORS_ORIGINS']=json.dumps([site])
    if 'PTS_CORS_ORIGINS' in values:values['PTS_CORS_ORIGINS']=site
    path=env/m['env_file'];path.write_text(''.join(k+'='+v+'\n' for k,v in values.items()));path.chmod(0o600)
+  content_policy_fixture.prepare(env)
   registry=json.loads((host.ROOT/'platform/deployment/registry.json').read_text())
   migrations={m['migration']['owner']:m['migration'] for m in manifests if 'migration' in m}
   for group in registry['migration_groups']:
@@ -64,7 +72,9 @@
  def migration_report(self,command,report):
   evidence=Path(command[command.index('-v')+1].removesuffix(':/evidence'))
   (evidence/'migrations.json').write_text(report if isinstance(report,str) else json.dumps(report))
- def deploy(self,root):return host.deploy('staging','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
+ def deploy(self,root):
+  with patch.object(host,'load_manifests',return_value=self.release_manifests):
+   return host.deploy('staging','a'*40,root/'images.json',root/'config.json',root/'attempt',root/'public.json')
  def success_report(self,command):
   if Path(command[command.index('--env-file')+1]).name!='scribeswell-migrations.env':return {'complete':True,'owners':{}}
   contract=host.scribeswell_contract();expected=contract.from_environ(host.env_values(Path(command[command.index('--env-file')+1])))
diff --git a/services/content-service/.gitignore b/services/content-service/.gitignore
--- a/services/content-service/.gitignore
+++ b/services/content-service/.gitignore
@@ -0,0 +1,2 @@
+/runtime-bundle/
+/.production-content-*/
diff --git a/services/content-service/CURRENT-CONTENT.md b/services/content-service/CURRENT-CONTENT.md
--- a/services/content-service/CURRENT-CONTENT.md
+++ b/services/content-service/CURRENT-CONTENT.md
@@ -0,0 +1,226 @@
+# Content ownership and private reads
+
+E1-CONTENT-READ adds v2 alongside unchanged legacy tables/migrations. No production
+activation, live adoption, browser session integration or PtS cutover is performed.
+Legacy v1 uploads/finalization remain available to their configured import caller.
+The legacy signed-read endpoint now fails closed with `legacy_read_disabled` (410).
+The old provider signing helper is not used by that route.
+
+Applications authorize users and domain associations before calling Content. Content
+only verifies its configured service, exact application, permitted operation/scope and
+stored immutable owner. No Access callback, browser cookie or user ACL engine is added.
+
+## Server credential policy
+
+Set CONTENT_SERVICE_POLICY_FILE to an external file owned by the API operating UID,
+mode0600, regular and not a symlink. Never commit keys. Example document shape:
+
+```json
+{"version":1,"services":[{"key":"EXTERNAL_SECRET","application_id":"pts","executor_actor_id":"00000000-0000-4000-8000-000000000001","operations":["create","finalize","metadata","read"],"scope_kinds":["application"]}]}
+```
+
+Use distinct keys per caller, a pre-established durable service actor UUID, exact names,
+and least operations/scope kinds. Selectors never grant access. No Identity/Auth admin
+key is required. Optional X-Initiator-Actor-Id and X-Initiator-Account-Id must be paired
+UUIDs asserted by the authorized caller after its own account verification. Content
+records these separately from the configured executor; neither is user authority here.
+X-Operation-Id may carry a UUID trace reference. No sensitive payload is logged.
+Both host and runtime open the descriptor without blocking before checking its type,
+owner and permissions. Policy JSON is bounded to 1MiB of UTF-8 bytes, rejects duplicate
+keys at every level, and requires ASCII credentials. Malformed request credentials
+receive canonical403 rather than escaping through string comparison errors.
+
+## HTTP contract
+
+POST `/v2/objects` accepts `{owner,sha256,size,media_type}`. Owner is one closed variant:
+`{application_id,kind:"application"}`, `{application_id,kind:"organization",org_id}` or
+`{application_id,kind:"account",account_id}`. Creation returns safe metadata, plus a
+900-second staging-only PUT URL while pending. Equal digests deduplicate only within
+exact app and scope; foreign owners receive distinct identities.
+
+POST `/v2/objects/{id}/finalize` accepts `{owner}`. A transaction claims one candidate;
+copy, bounded digest/length/media verification happen outside SQL, followed by atomic
+publication and event. Concurrent finalizers cannot overwrite or take over a claim.
+Ready retries resolve the same representation. Provider candidates include claim UUID.
+Failed/uncertain publication requires explicit stopped-executor recovery; no blind copy
+retry or startup migration is used.
+
+GET `/v2/objects/{id}` returns metadata; GET/HEAD `/v2/objects/{id}/bytes` streams bytes.
+Authorized pending/finalizing/failed byte reads return safe409 `content.not_ready` without
+size/type metadata; an unknown or foreign owner identity returns404 `content.missing`.
+Query parameters supply application_id, kind and applicable org_id/account_id. All use
+X-Service-Key. Reads expose no provider locator, signed read URL or token. Successful
+and denied private responses are private no-store. V2 errors have stable error_id,
+a safe error string and typed details; caller logic must use error_id.
+
+The stream contract supports full/single bounded/open/suffix ranges, strong ETag and
+If-Range fallback, correct 200/206/416 and HEAD without bytes. Multiple/malformed ranges
+are rejected before streaming after authorization. Transfer bounds: 1MiB chunks, 5s
+connect, 30s upstream idle, 900s total, 16 streams per instance and two per asserted
+verified account. Excess is safe429 with Retry-After. Preflight releases capacity on
+failure; disconnect/failure closes upstream and aborts incomplete bytes. Never append
+JSON or retry a partial response. Observations distinguish requested, started, completed
+and failed; completion does not claim the browser saved a file. Inline active HTML/SVG
+is not allowed. Browser/gateway qualification belongs to PTS-ADOPT/E4.
+
+## Controlled migration and explicit adoption
+
+Provision a content_migrator nonadministrator schema owner, separate content_runtime
+with only migration-granted SQL rights, and separate content_operator. Keep the ledger
+and migration credentials unavailable to runtime. Run ordinary Alembic controlled
+upgrade using CONTENT_MIGRATION_DATABASE_URL; the owner wrapper serializes, checks the
+expected login/schema and bounds lock/transaction waits. PostgreSQL17+ is required.
+Do not run migrations during API/worker startup. A migration failure blocks activation.
+Retain current schema/data, reconcile state and retry forward; never automatically undo
+an applied migration.
+
+Adoption requires a planned maintenance window with previous/non-enforcing consumers
+stopped or gated. Independently inventory application associations without cross-owner
+SQL. Supply a closed version1 manifest with objects containing source_org_id,
+source_content_id, expected sha256/size/media_type, exact owner and source association
+references. An independent approved application export is required through --inventory:
+`{version:1,sources:[{source_org_id,source_content_id,owner,associations}]}`. Content
+compares each selected source, target owner and exact association set before any SQL or
+provider work. Unknown sources and missing/unexpected references fail closed. The release
+owner must verify that this inventory is the actual owning application's approved export;
+Content cannot establish application associations by querying another owner's tables.
+No blanket org-to-PtS mapping, provider URL or body-supplied adoption actor.
+
+The supported historical adoption baseline is canonical UUID content IDs produced by
+the retained v1 API, stored unchanged as text. Selected IDs preserve their exact canonical
+UUID string. The legacy SQL column permits arbitrary text, so the global inventory must
+identify any noncanonical/non-UUID IDs for explicit resolution before including them in
+this baseline; parsing them into replacement UUIDs or silently skipping them is forbidden.
+This delivery does not claim that every historical text identifier has been adopted.
+
+Run `adoption.py --manifest PATH --inventory APP_EXPORT_PATH --executor-actor-id UUID
+--maintenance-and-association-inventory-confirmed` with migration credentials only.
+Global ID inventory rejects collisions even outside selected source partitions. Unknown,
+nonready or mismatched bytes abort. Each item uses a unique verified candidate outside
+SQL; publication and immutable mapping commit atomically. Source IDs, tables, original
+scope/actor/event evidence and association references remain intact. Exact repeated
+manifest execution resumes; changed manifests fail. Partial success is retained and
+reconciled using the same manifest. Unpublished candidates remain retained for later
+owner-controlled reclamation; this delivery does not run cleanup workers.
+
+Interrupted v2 finalization has two explicit migration-only terminal recovery outcomes.
+Stop the original executor first and retain its process/claim/provider inventory under
+restricted operator access. Record the exact owner, content UUID, original claim UUID,
+recovering durable executor actor UUID, new recovery operation UUID and the SHA256 of
+the retained canonical evidence inventory. Canonicalize that inventory as UTF-8 JSON
+with sorted keys, compact comma/colon separators and no trailing newline before hashing;
+retain both source inventory and digest. The lowercase 64-hex digest binds the operator's
+evidence; it does not replace the independent stopped-executor check.
+
+Run the closed operator CLI with migration credentials, never the API runtime identity:
+
+```bash
+python recovery_cli.py publish --owner OWNER_JSON --content-id UUID --claim-id UUID \
+  --executor-actor-id UUID --operation-id UUID --evidence-sha256 LOWERCASE_SHA256 \
+  --executor-stopped-confirmed
+```
+
+`publish` uses `reconcile_finalization` to re-verify the same original candidate outside
+SQL locks, then publishes it and immutable recovery evidence in one short transaction.
+It never recopies staging, allocates a replacement candidate or allows another writer.
+When the candidate is missing or cannot be verified, investigate and choose `fail`
+explicitly with the same required inputs. `fail_finalization` atomically marks only the
+still-finalizing exact claim failed and appends its evidence event. An outage alone
+never selects failure. Both outcomes require `content_migrator`; runtime cannot adopt,
+recover, reset or fail a claim. These tools are excluded from the runtime image.
+
+Recovery events use fixed `finalization_recovery_published:sha256:<digest>` or
+`finalization_recovery_failed:sha256:<digest>` event types, version1, with the operation
+UUID and server-managed recovering executor. Exact operation/evidence/claim retries
+resolve the retained terminal result. Changed evidence, owner, claim, executor or outcome
+conflicts; an operation cannot be reused for another identity. Event insertion failure
+rolls back the state transition. Failure retains the old ID, claim, candidate and all
+history while allowing ordinary scoped-digest creation to allocate a new identity.
+The failed old identity can never publish later. The legacy recovery tool stays separate.
+
+## Coordinated release gate and diagnostics
+
+Host preflight refuses a release containing Content and PtS unless the PtS build
+manifest declares `content_read_contract: owned-private-stream-v2`. Missing, old,
+unknown and nonstring values fail before image pulls, migrations or activation. No
+environment boolean bypass exists. The current PtS manifest deliberately has no such
+declaration: PTS-ADOPT earns it through coordinated consumer, browser and maintenance
+proof. A valid Content service policy alone cannot activate the legacy reader.
+
+Before a future coordinated release, stop or gate every old/non-enforcing consumer
+during the planned maintenance window and inventory active/in-flight work. Prove actual
+previous-version compatibility for any component allowed to keep running; the additive
+database migration does not make the old signed-read consumer compatible with v2.
+Required migration failure blocks activation. Preserve already-applied schema/data and
+published bytes, reconcile actual migration/consumer state, then recover forward using
+the compatible coordinated release. Never restart an incompatible reader as rollback,
+undo applied migrations automatically, or restore signed-read links. No production
+activation is authorized by this runbook.
+
+The dedicated `agriplatform.content` logger keeps its own INFO handler while Uvicorn
+and third-party logging remain critical-only and access logging stays disabled. Its
+JSON observations contain only fixed service/action/error-category/outcome, elapsed
+milliseconds and operation UUID, plus content UUID after authorization. Selected
+provider construction/preflight, transfer/cancellation, teardown and audit failures
+remain observable even if business audit SQL is unavailable. No raw exceptions,
+provider locations/URLs, keys, headers, account/actor fields or payloads enter those
+records. Business audit remains separate. A stream completes only after the terminal
+ASGI body send succeeds; a normal ASGI2.3 cancellation return is insufficient.
+
+Restrict operational log access to authorized deployment/support operators. The existing
+host Docker log rotation bounds each container to three 10MiB files. Before eventual
+release, verify that rotation on the actual host and configure any external collector
+with restricted access and a maximum seven-day operational retention; do not export
+unbounded logs or reuse this diagnostic retention for immutable business audit.
+
+## Delivery evidence and impact
+
+Tests live under tests/test_owned_content.py, test_adoption.py and test_streaming.py;
+root-owned native evidence must additionally prove real restricted grants/RLS, alternate
+writes, clean/adopt/mismatch/failure/retry, fixed provider versions/replay/ranges, and
+128MiB throttled memory/cancellation. Unit doubles do not establish those outcomes.
+Repeatable isolated database/provider/HTTP/race/large/container qualification is described
+in [the native proof instructions](tests/NATIVE-PROOFS.md); use only its explicitly bound
+synthetic fixture targets and retain partial inventories on failure.
+
+The review regression tests map release incompatibility to
+platform/deployment/tests/test_content_consumer_contract.py; malformed credentials,
+both bounded policy parsers, declared headers, ASGI2.3 cancellation, prepare/If-Range
+and actual asynchronous S3 signing to tests/test_review_repairs.py; stopped-executor
+recovery inputs/CLI to tests/test_adoption.py; and actual redacted diagnostic records
+under critical-only hosting to tests/test_diagnostics.py. Native proofs additionally
+establish recovery permissions, event-failure rollback and scoped-digest replacement.
+
+Scaffold: local proven conventional owner migration helper reused, no new runtime
+framework. Shared UI and agent context unchanged. Accepted ADRs unchanged. Owner API,
+credential policy and maintenance/recovery documentation updated here. S3 is the first
+supported provider; Azure, expiry/late-upload cleanup and association workers remain E4.
+
+## Frozen runtime packaging
+
+Content owns its Python3.15 pyproject.toml/uv.lock and does not install from PtS's
+requirements. Use deployment/package_runtime.py with explicit absolute --python, --uv,
+--cache and fresh --output paths. The selected Python3.15.0 and uv0.13.1 build offline
+with --frozen --no-dev. Failed work is retained; an occupied output is never replaced.
+The verifier binds owner source/lock inputs and the complete produced bundle inventory;
+changed source, missing provider dependencies or unexpected payload blocks the build.
+
+The pinned carrier image copies only verified interpreter, site packages and runtime
+sources. It runs as UID/GID65532 with access logging disabled. Migration/adoption tools,
+credentials and tests are outside runtime image input. Root owns actual frozen bundle,
+image, hardened launch and release evidence; passing packaging unit tests is not image
+qualification. Mount the external mode0600 policy for the runtime UID at release.
+
+The generated owner openapi.json is produced by export_openapi.py from source DTOs.
+Never hand-edit it. Metadata/session, binary200/206 and canonical error status schemas
+are declared by owned_api.py; v2 request validation returns canonical400.
+
+Host release preflight requires the fixed external envdir/content-service-policy.json,
+owned by UID65532 with mode0600. content.env must select exactly
+/run/secrets/content-service-policy.json. Preflight validates the private descriptor and
+closed policy before migrations or activation. The owning gateway renderer adds that
+single read-only bind with automatic host-file creation disabled; Content is not public.
+The host release process needs authority to read this service-owned private file.
+Obsolete ACCESS_URL/PTS_SERVICE_KEY/CONTENT_SERVICE_KEY inputs are rejected. Legacy v1
+import key/org inputs belong only to separately gated import execution, since ordinary
+host runtime preflight rejects IMPORT credentials.
diff --git a/services/content-service/adoption.py b/services/content-service/adoption.py
--- a/services/content-service/adoption.py
+++ b/services/content-service/adoption.py
@@ -0,0 +1,228 @@
+"""Explicit migration-authority adoption; no blanket tenant mapping or runtime route."""
+import argparse
+import hashlib
+import json
+import os
+import re
+from uuid import UUID,uuid4
+from pydantic import BaseModel,ConfigDict,Field,model_validator
+from sqlalchemy import create_engine,text
+from contracts import Owner,CreateContent
+from repository import Repository
+from service_policy import Caller
+
+
+class AdoptionItem(BaseModel):
+    model_config=ConfigDict(extra='forbid',frozen=True)
+    source_org_id: UUID
+    source_content_id: UUID
+    sha256: str=Field(pattern='^[a-f0-9]{64}$')
+    size: int=Field(gt=0,le=134217728)
+    media_type: str
+    owner: Owner
+    associations: list[str]
+
+    @model_validator(mode='after')
+    def valid(self):
+        CreateContent(owner=self.owner,sha256=self.sha256,size=self.size,media_type=self.media_type)
+        if len(set(self.associations))!=len(self.associations) or any(not value or len(value)>512 for value in self.associations):
+            raise ValueError('adoption_associations_invalid')
+        return self
+
+
+class AdoptionManifest(BaseModel):
+    model_config=ConfigDict(extra='forbid',frozen=True)
+    version: int
+    objects: list[AdoptionItem]
+
+    @model_validator(mode='after')
+    def closed(self):
+        if self.version!=1 or not self.objects or len({item.source_content_id for item in self.objects})!=len(self.objects):
+            raise ValueError('adoption_manifest_invalid')
+        return self
+
+
+class InventorySource(BaseModel):
+    model_config=ConfigDict(extra='forbid',frozen=True)
+    source_org_id: UUID
+    source_content_id: UUID
+    owner: Owner
+    associations: list[str]
+
+    @model_validator(mode='after')
+    def unique(self):
+        if len(set(self.associations))!=len(self.associations) or any(not value or len(value)>512 for value in self.associations):
+            raise ValueError('adoption_associations_invalid')
+        return self
+
+
+class AdoptionInventory(BaseModel):
+    """Independent approved application export; Content never queries app tables."""
+    model_config=ConfigDict(extra='forbid',frozen=True)
+    version: int
+    sources: list[InventorySource]
+
+    @model_validator(mode='after')
+    def unique(self):
+        if self.version!=1 or not self.sources or len({item.source_content_id for item in self.sources})!=len(self.sources):
+            raise ValueError('adoption_inventory_invalid')
+        return self
+
+
+def validate_inventory(manifest,inventory):
+    allowed={(item.source_org_id,item.source_content_id):item for item in inventory.sources}
+    for item in manifest.objects:
+        source=allowed.get((item.source_org_id,item.source_content_id))
+        if source is None:raise ValueError('adoption_source_not_in_inventory')
+        if source.owner!=item.owner:raise ValueError('adoption_owner_inventory_mismatch')
+        if set(source.associations)!=set(item.associations):raise ValueError('adoption_association_inventory_mismatch')
+
+
+def fingerprint(manifest):
+    return hashlib.sha256(json.dumps(manifest.model_dump(mode='json'),sort_keys=True,separators=(',',':')).encode()).hexdigest()
+
+
+def _source(c,item):
+    identity=str(item.source_content_id)
+    rows=c.execute(text('SELECT * FROM content.objects WHERE id=:id'),{'id':identity}).mappings().all()
+    if len(rows)!=1 or str(rows[0]['org_id'])!=str(item.source_org_id):raise ValueError('adoption_unknown_or_colliding_identity')
+    source=rows[0]
+    if source['state']!='ready' or (source['sha256'],source['size'],source['media_type'])!=(item.sha256,item.size,item.media_type):
+        raise ValueError('adoption_byte_identity_mismatch')
+    return dict(source)
+
+
+def adopt(db,storage,manifest,executor_actor_id,inventory):
+    """Rehearse under maintenance after independent app-association inventory approval.
+
+    The manifest records externally inventoried source association references. Content
+    cannot query application-owned tables; release evidence must prove that inventory.
+    Every source ID is checked globally, including unselected organization partitions.
+    """
+    validate_inventory(manifest,inventory)
+    digest=fingerprint(manifest)
+    repo=Repository(db)
+    for item in manifest.objects:
+        caller=Caller(item.owner.application_id,UUID(str(executor_actor_id)),frozenset(),frozenset())
+        with repo.scope(item.owner,caller) as c:
+            if c.execute(text('SELECT current_user')).scalar()!='content_migrator':raise ValueError('adoption_migration_authority_required')
+            source=_source(c,item)
+            existing=c.execute(text('SELECT * FROM content.legacy_adoptions WHERE source_org_id=:org AND source_content_id=:id'),{'org':item.source_org_id,'id':str(item.source_content_id)}).mappings().one_or_none()
+            if existing:
+                if existing['manifest_sha256']!=digest:raise ValueError('adoption_manifest_changed')
+                continue
+            if c.execute(text('SELECT id FROM content.owned_objects WHERE id=:id'),{'id':str(item.source_content_id)}).scalar():raise ValueError('adoption_identity_collision')
+        claim=uuid4()
+        # Candidate is attempt unique, sealed/verified outside any DB transaction.
+        locator=storage.seal_candidate(f'{item.source_org_id}/sealed/{item.source_content_id}',
+            f'owned/adopted/{item.source_content_id}/{claim}',item.sha256,item.size,item.media_type)
+        with repo.scope(item.owner,caller) as c:
+            c.execute(text("SELECT pg_advisory_xact_lock(hashtextextended('content-adoption-v1',0))"))
+            if _source(c,item)!=source:raise ValueError('adoption_source_changed')
+            existing=c.execute(text('SELECT manifest_sha256 FROM content.legacy_adoptions WHERE source_org_id=:org AND source_content_id=:id'),{'org':item.source_org_id,'id':str(item.source_content_id)}).scalar()
+            if existing:
+                if existing!=digest:raise ValueError('adoption_manifest_changed')
+                continue
+            p=item.owner.parameters() | {'id':str(item.source_content_id),'sha':item.sha256,'size':item.size,'mime':item.media_type,
+                'claim':claim,'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}
+            c.execute(text('''INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,account_id,sha256,size,media_type,state,claim_id,provider_bucket,provider_key,provider_version,provider_etag)
+              VALUES(:id,:app,:kind,NULLIF(:org,'')::uuid,NULLIF(:account,'')::uuid,:sha,:size,:mime,'ready',:claim,:bucket,:key,:version,:etag)'''),p)
+            c.execute(text('''INSERT INTO content.legacy_adoptions(source_org_id,source_content_id,content_id,manifest_sha256,source_associations,source_created_by,source_created_at)
+              VALUES(:org,:id,:id,:manifest,CAST(:associations AS jsonb),:actor,:created)'''),
+              {'org':item.source_org_id,'id':str(item.source_content_id),'manifest':digest,'associations':json.dumps(item.associations),'actor':source['created_by'],'created':source['created_at']})
+            repo.event(c,str(item.source_content_id),'legacy_adopted',claim)
+    return digest
+
+
+RECOVERY_PREFIX='finalization_recovery_'
+
+
+def _recovery_inputs(identity,claim,executor,operation,evidence,stopped):
+    if stopped is not True:raise ValueError('recovery_stopped_executor_required')
+    if not isinstance(evidence,str) or re.fullmatch('[a-f0-9]{64}',evidence) is None:
+        raise ValueError('recovery_evidence_invalid')
+    try:return tuple(UUID(str(value)) for value in (identity,claim,executor,operation))
+    except (ValueError,TypeError,AttributeError):raise ValueError('recovery_reference_invalid') from None
+
+
+def _recovery_state(c,owner,identity,claim,executor,operation,event,*,lock=False):
+    if c.execute(text('SELECT current_user')).scalar()!='content_migrator':
+        raise ValueError('recovery_migration_authority_required')
+    if lock:
+        # Serialize the operation across identities before taking its content guard.
+        c.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:operation,0))"),{'operation':'content-recovery:'+str(operation)})
+    row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id
+      AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
+      AND coalesce(account_id::text,'')=:account"""+(' FOR UPDATE' if lock else '')),
+      owner.parameters()|{'id':str(identity)}).mappings().one_or_none()
+    if row is None or row['claim_id']!=claim:raise ValueError('recovery_claim_conflict')
+    existing=c.execute(text('SELECT content_id,event_type,executor_actor_id FROM content.owned_events WHERE operation_id=:operation'),{'operation':operation}).mappings().all()
+    terminal='ready' if event.startswith(RECOVERY_PREFIX+'published:') else 'failed'
+    if existing:
+        if len(existing)!=1 or (existing[0]['content_id'],existing[0]['event_type'],existing[0]['executor_actor_id'])!=(str(identity),event,executor) or row['state']!=terminal:
+            raise ValueError('recovery_operation_conflict')
+        return dict(row),True
+    if row['state']!='finalizing':raise ValueError('recovery_claim_conflict')
+    return dict(row),False
+
+
+def _recover(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped,outcome):
+    identity,claim,executor,operation=_recovery_inputs(identity,claim,executor_actor_id,operation_id,evidence_sha256,executor_stopped)
+    event=RECOVERY_PREFIX+outcome+':sha256:'+evidence_sha256
+    caller=Caller(owner.application_id,executor,frozenset(),frozenset());repo=Repository(db)
+    with repo.scope(owner,caller) as c:
+        row,resolved=_recovery_state(c,owner,identity,claim,executor,operation,event)
+    if resolved:return row
+    locator=None
+    if outcome=='published':
+        # The exact original candidate is re-verified, never copied or allocated.
+        key=f'owned/sealed/{identity}/{claim}'
+        locator=storage.verify_candidate(key,row['sha256'],row['size'],row['media_type'])
+        if locator.get('key')!=key:raise ValueError('recovery_candidate_conflict')
+    with repo.scope(owner,caller) as c:
+        row,resolved=_recovery_state(c,owner,identity,claim,executor,operation,event,lock=True)
+        if resolved:return row
+        params={'id':str(identity),'claim':claim}
+        if locator is None:
+            statement="UPDATE content.owned_objects SET state='failed' WHERE id=:id AND state='finalizing' AND claim_id=:claim RETURNING *"
+        else:
+            params|={'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}
+            statement="""UPDATE content.owned_objects SET state='ready',provider_bucket=:bucket,provider_key=:key,
+              provider_version=:version,provider_etag=:etag WHERE id=:id AND state='finalizing' AND claim_id=:claim RETURNING *"""
+        updated=c.execute(text(statement),params).mappings().one_or_none()
+        if updated is None:raise ValueError('recovery_claim_conflict')
+        # The state and immutable evidence share one transaction. Failure rolls back
+        # both, preserving the original claim/candidate for deliberate reconciliation.
+        repo.event(c,identity,event,operation)
+        return dict(updated)
+
+
+def reconcile_finalization(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped=False):
+    return _recover(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,
+                    executor_stopped=executor_stopped,outcome='published')
+
+
+def fail_finalization(db,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped=False):
+    return _recover(db,None,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,
+                    executor_stopped=executor_stopped,outcome='failed')
+
+
+
+def main():
+    parser=argparse.ArgumentParser(description=__doc__)
+    parser.add_argument('--manifest',required=True)
+    parser.add_argument('--inventory',required=True)
+    parser.add_argument('--executor-actor-id',type=UUID,required=True)
+    parser.add_argument('--maintenance-and-association-inventory-confirmed',action='store_true',required=True)
+    args=parser.parse_args()
+    try:
+        manifest=AdoptionManifest.model_validate_json(open(args.manifest).read())
+        inventory=AdoptionInventory.model_validate_json(open(args.inventory).read())
+        from provider import Storage
+        db=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],hide_parameters=True)
+        adopt(db,Storage(),manifest,args.executor_actor_id,inventory)
+    except Exception:raise SystemExit('adoption_failed_requires_reconciliation') from None
+    print('adoption_completed')
+
+
+if __name__=='__main__':main()
diff --git a/services/content-service/client.py b/services/content-service/client.py
--- a/services/content-service/client.py
+++ b/services/content-service/client.py
@@ -0,0 +1,56 @@
+"""Server-side streaming client for the Content HTTP contract.
+
+Applications retain current user authorization and expose their own authenticated route.
+This module accepts no provider URL and never retries a partially consumed response.
+"""
+from contextlib import asynccontextmanager
+from dataclasses import dataclass
+from urllib.parse import urlsplit
+from uuid import UUID
+import httpx
+
+
+@dataclass
+class ContentError(Exception):
+    status: int
+    error_id: str
+
+
+class ContentClient:
+    def __init__(self,base_url,service_key,application_id,transport=None):
+        parsed=urlsplit(base_url)
+        if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
+            raise ValueError('content_service_address_invalid')
+        self.base_url=base_url.rstrip('/');self.key=service_key;self.application_id=application_id;self.transport=transport
+
+    @asynccontextmanager
+    async def read(self,identity,owner,*,account_id,actor_id,operation_id,method='GET',range_header=None,if_range=None):
+        identity=str(UUID(str(identity)))
+        if method not in ('GET','HEAD') or owner.get('application_id')!=self.application_id:raise ValueError('content_request_invalid')
+        headers={'X-Service-Key':self.key,'X-Initiator-Account-Id':str(UUID(str(account_id))),
+                 'X-Initiator-Actor-Id':str(UUID(str(actor_id))),'X-Operation-Id':str(UUID(str(operation_id)))}
+        if range_header is not None:headers['Range']=range_header
+        if if_range is not None:headers['If-Range']=if_range
+        async with httpx.AsyncClient(transport=self.transport,timeout=httpx.Timeout(connect=5,read=30,write=30,pool=5),follow_redirects=False,trust_env=False) as client:
+            try:
+                async with client.stream(method,self.base_url+'/v2/objects/'+identity+'/bytes',params=owner,headers=headers) as response:
+                    if response.status_code not in (200,206):
+                        data=b''
+                        async for part in response.aiter_bytes(4096):
+                            data+=part
+                            if len(data)>65536:raise ContentError(503,'content.invalid_response')
+                        try:
+                            import json
+                            code=json.loads(data)['error_id']
+                            if not isinstance(code,str) or not code.startswith('content.') or len(code)>128:raise ValueError()
+                        except (ValueError,KeyError,TypeError):code='content.invalid_response'
+                        raise ContentError(response.status_code,code)
+                    if (response.headers.get('x-content-id')!=identity
+                        or response.headers.get('cache-control')!='private, no-store'
+                        or response.headers.get('x-content-type-options')!='nosniff'
+                        or not response.headers.get('etag','').startswith('"')
+                        or not response.headers.get('content-length','').isdigit()
+                        or response.status_code==206 and 'content-range' not in response.headers):
+                        raise ContentError(503,'content.invalid_response')
+                    yield response
+            except httpx.HTTPError:raise ContentError(503,'content.unavailable') from None
diff --git a/services/content-service/contracts.py b/services/content-service/contracts.py
--- a/services/content-service/contracts.py
+++ b/services/content-service/contracts.py
@@ -0,0 +1,64 @@
+"""Closed server-to-server owner contracts. Selectors never confer authority."""
+from typing import Literal
+from uuid import UUID
+from pydantic import BaseModel, ConfigDict, Field, model_validator
+
+
+class Owner(BaseModel):
+    model_config = ConfigDict(extra='forbid', frozen=True)
+    application_id: str = Field(pattern=r'^[a-z][a-z0-9-]{0,62}$')
+    kind: Literal['application', 'organization', 'account']
+    org_id: UUID | None = None
+    account_id: UUID | None = None
+
+    @model_validator(mode='after')
+    def closed(self):
+        if (self.kind == 'application' and (self.org_id or self.account_id)
+                or self.kind == 'organization' and (not self.org_id or self.account_id)
+                or self.kind == 'account' and (not self.account_id or self.org_id)):
+            raise ValueError('owner_scope_invalid')
+        return self
+
+    def parameters(self):
+        return {'app': self.application_id, 'kind': self.kind,
+                'org': str(self.org_id) if self.org_id else '',
+                'account': str(self.account_id) if self.account_id else ''}
+
+
+class CreateContent(BaseModel):
+    model_config = ConfigDict(extra='forbid')
+    owner: Owner
+    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
+    size: int = Field(gt=0, le=134217728)
+    media_type: Literal['application/pdf','image/jpeg','image/png','text/plain',
+                        'application/xml','text/html','application/json','application/octet-stream']
+
+
+class OwnerCommand(BaseModel):
+    model_config = ConfigDict(extra='forbid')
+    owner: Owner
+
+
+class ContentMetadata(BaseModel):
+    model_config=ConfigDict(extra='forbid')
+    id: UUID
+    application_id: str
+    scope_kind: Literal['application','organization','account']
+    org_id: UUID | None = None
+    account_id: UUID | None = None
+    sha256: str
+    size: int
+    media_type: str
+    state: Literal['pending','finalizing','ready','failed']
+
+
+class ContentSession(ContentMetadata):
+    url: str | None = None
+    expires_in: int | None = None
+
+
+class ContentErrorResponse(BaseModel):
+    model_config=ConfigDict(extra='forbid')
+    error_id: str
+    error: str
+    details: dict[str,str|int] = Field(default_factory=dict)
diff --git a/services/content-service/database-tools/owned_migration.py b/services/content-service/database-tools/owned_migration.py
--- a/services/content-service/database-tools/owned_migration.py
+++ b/services/content-service/database-tools/owned_migration.py
@@ -0,0 +1,86 @@
+"""Controlled PostgreSQL migrations; Alembic owns history, owners own schema/grants.
+
+This wrapper is not a database privilege auditor. Provision least privilege separately
+and prove actual allow/deny behavior with the consuming application's integration tests.
+"""
+from contextlib import contextmanager
+from dataclasses import dataclass
+from hashlib import sha256
+import re
+
+
+class MigrationError(Exception):
+    """A fixed safe identifier, never DB diagnostics or connection strings."""
+
+
+@dataclass(frozen=True)
+class MigrationPolicy:
+    schema: str
+    migrator: str
+    runtime: str
+    operator: str
+
+    def __post_init__(self):
+        names = (self.schema, self.migrator, self.runtime, self.operator)
+        if (any(type(v) is not str or re.fullmatch(r'[a-z][a-z0-9_]{0,62}', v) is None for v in names)
+                or len(set(names[1:])) != 3):
+            raise MigrationError('owned_migration_policy_invalid')
+
+
+# Check the selected login, not every role/object in the database. PostgreSQL enforces
+# grants; Alembic resolves revisions. Neither needs a second catalogue implementation.
+IDENTITY = """/* identity */ SELECT current_user AS current, session_user AS session,
+ pg_get_userbyid(d.datdba) AS database_owner,
+ r.rolsuper AS superuser, r.rolbypassrls AS bypassrls, r.rolcreatedb AS createdb,
+ r.rolcreaterole AS createrole, r.rolreplication AS replication
+ FROM pg_catalog.pg_roles r CROSS JOIN pg_catalog.pg_database d
+ WHERE r.rolname=current_user AND d.datname=current_database()"""
+SCHEMA = """/* schema */ SELECT pg_get_userbyid(nspowner) AS owner
+ FROM pg_catalog.pg_namespace WHERE nspname=:schema"""
+
+
+def _check_connection(connection, policy):
+    from sqlalchemy import text
+    identities = connection.execute(text(IDENTITY)).mappings().all()
+    if len(identities) != 1:
+        raise MigrationError('owned_migration_authority_invalid')
+    identity = identities[0]
+    if (identity['current'] != policy.migrator or identity['session'] != policy.migrator
+            or identity['database_owner'] in (policy.migrator, policy.runtime, policy.operator)
+            or any(identity[key] for key in ('superuser', 'bypassrls', 'createdb', 'createrole', 'replication'))):
+        raise MigrationError('owned_migration_authority_invalid')
+    schemas = connection.execute(text(SCHEMA), {'schema': policy.schema}).mappings().all()
+    if schemas != [{'owner': policy.migrator}]:
+        raise MigrationError('owned_migration_schema_invalid')
+
+
+@contextmanager
+def migration_transaction(engine, policy):
+    """Serialize one owner's controlled migrations, with bounded PostgreSQL17+ waits.
+
+    A successful exit commits. Any failure blocks the caller; reconcile actual state
+    before retrying. This does not coordinate multiple owner histories or activate a
+    release. Keep migration credentials out of API/worker startup.
+    """
+    from sqlalchemy import text
+    if type(policy) is not MigrationPolicy:
+        raise MigrationError('owned_migration_policy_invalid')
+    try:
+        with engine.begin() as connection:
+            for setting in ("SET LOCAL search_path=pg_catalog,pg_temp", "SET LOCAL lock_timeout='3s'",
+                            "SET LOCAL statement_timeout='30s'", "SET LOCAL idle_in_transaction_session_timeout='10s'",
+                            "SET LOCAL transaction_timeout='60s'"):
+                connection.execute(text(setting))
+            _check_connection(connection, policy)
+            key = int.from_bytes(sha256(('owned-migration-v1:' + policy.schema).encode()).digest()[:8], 'big', signed=True)
+            connection.execute(text('SELECT pg_catalog.pg_advisory_xact_lock(:key)'), {'key': key})
+            yield connection
+    except MigrationError as error:
+        # A migration may itself raise MigrationError with an unsafe message/cause.
+        # Reconstruct known identifiers so exception chains cannot render DB secrets.
+        code = str(error)
+        if code not in ('owned_migration_authority_invalid', 'owned_migration_schema_invalid'):
+            code = 'owned_migration_failed_requires_reconciliation'
+        raise MigrationError(code) from None
+    except Exception:
+        raise MigrationError('owned_migration_failed_requires_reconciliation') from None
diff --git a/services/content-service/deployment/Dockerfile b/services/content-service/deployment/Dockerfile
--- a/services/content-service/deployment/Dockerfile
+++ b/services/content-service/deployment/Dockerfile
@@ -1,10 +1,15 @@
-FROM python:3.12-slim-bookworm
-ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
-WORKDIR /app
-COPY apps/pts/requirements.txt /tmp/requirements.txt
-RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd --uid 10001 --create-home api
-COPY services/content-service/*.py services/content-service/
-USER 10001:10001
+# The pinned carrier supplies OS libraries; Content runs the selected frozen Python3.15 bundle.
+FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e AS verified
+ENV PYTHONDONTWRITEBYTECODE=1
+COPY services/content-service /binding
+RUN ["/binding/runtime-bundle/python/bin/python3.15", "/binding/deployment/verify_runtime.py", "--root", "/binding", "--bundle", "/binding/runtime-bundle"]
+FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e
+COPY --from=verified --chown=65532:65532 /binding/runtime-bundle/python /opt/python
+COPY --from=verified --chown=65532:65532 /binding/runtime-bundle/site-packages /opt/site-packages
+COPY --from=verified --chown=65532:65532 /binding/runtime-bundle/owner-code /srv
+ENV PATH=/opt/python/bin:$PATH PYTHONPATH=/opt/site-packages PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
+WORKDIR /srv
+USER 65532:65532
 EXPOSE 8000
-HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=4 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
-CMD ["uvicorn", "main:app", "--app-dir", "services/content-service", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "critical", "--timeout-graceful-shutdown", "20"]
+HEALTHCHECK --interval=5s --timeout=2s --start-period=10s --retries=4 CMD ["/opt/python/bin/python3.15", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1)"]
+CMD ["/opt/python/bin/python3.15", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "critical", "--timeout-graceful-shutdown", "20"]
diff --git a/services/content-service/deployment/Dockerfile.dockerignore b/services/content-service/deployment/Dockerfile.dockerignore
--- a/services/content-service/deployment/Dockerfile.dockerignore
+++ b/services/content-service/deployment/Dockerfile.dockerignore
@@ -1,9 +1,21 @@
 **
-!apps/pts/requirements.txt
-!services/content-service/*.py
-**/.env*
-**/__pycache__/**
-**/.pytest_cache/**
-**/tests/**
-**/*.pyc
-**/.local/**
+!services/
+!services/content-service/
+!services/content-service/runtime-bundle/
+!services/content-service/runtime-bundle/**
+!services/content-service/deployment/
+!services/content-service/deployment/Dockerfile
+!services/content-service/deployment/Dockerfile.dockerignore
+!services/content-service/deployment/package_runtime.py
+!services/content-service/deployment/verify_runtime.py
+!services/content-service/pyproject.toml
+!services/content-service/uv.lock
+!services/content-service/main.py
+!services/content-service/contracts.py
+!services/content-service/service_policy.py
+!services/content-service/repository.py
+!services/content-service/owned_api.py
+!services/content-service/provider.py
+!services/content-service/streaming.py
+!services/content-service/client.py
+!services/content-service/diagnostics.py
diff --git a/services/content-service/deployment/manifest.json b/services/content-service/deployment/manifest.json
--- a/services/content-service/deployment/manifest.json
+++ b/services/content-service/deployment/manifest.json
@@ -1,8 +1,6 @@
 {
   "id": "content",
-  "depends_on": [
-    "access"
-  ],
+  "depends_on": [],
   "dockerfile": "services/content-service/deployment/Dockerfile",
   "env_file": "content.env",
   "health_path": "/health",
@@ -14,28 +12,29 @@
   },
   "required_env": [
     "CONTENT_DATABASE_URL",
-    "ACCESS_URL",
-    "PTS_SERVICE_KEY",
-    "CONTENT_SERVICE_KEY",
     "CONTENT_BUCKET",
     "CONTENT_S3_ENDPOINT",
     "CONTENT_S3_REGION",
     "CONTENT_S3_ACCESS_KEY",
-    "CONTENT_S3_SECRET_KEY"
+    "CONTENT_S3_SECRET_KEY",
+    "CONTENT_SERVICE_POLICY_FILE"
   ],
   "database_roles": {
     "CONTENT_DATABASE_URL": "content_runtime"
   },
   "smoke_env": {
     "CONTENT_DATABASE_URL": "postgresql+psycopg://fixture:fixture@localhost/fixture",
-    "ACCESS_URL": "http://access:8000",
-    "PTS_SERVICE_KEY": "fixture-pts",
-    "CONTENT_SERVICE_KEY": "fixture-content",
     "CONTENT_BUCKET": "fixture-private",
     "CONTENT_S3_ENDPOINT": "https://fixture.supabase.co/storage/v1/s3",
     "CONTENT_S3_REGION": "eu-west-1",
     "CONTENT_S3_ACCESS_KEY": "fixture-s3",
-    "CONTENT_S3_SECRET_KEY": "fixture-secret"
+    "CONTENT_S3_SECRET_KEY": "fixture-secret",
+    "CONTENT_SERVICE_POLICY_FILE": "/run/secrets/content-service-policy.json"
   },
-  "smoke_artifacts": []
+  "smoke_artifacts": [],
+  "forbidden_env": [
+    "ACCESS_URL",
+    "PTS_SERVICE_KEY",
+    "CONTENT_SERVICE_KEY"
+  ]
 }
diff --git a/services/content-service/deployment/package_runtime.py b/services/content-service/deployment/package_runtime.py
--- a/services/content-service/deployment/package_runtime.py
+++ b/services/content-service/deployment/package_runtime.py
@@ -0,0 +1,53 @@
+"""Explicit offline Content production packaging from this owner's frozen lock."""
+import argparse
+import json
+import os
+from pathlib import Path
+import shutil
+import subprocess
+import sys
+import tempfile
+import importlib.util
+_spec=importlib.util.spec_from_file_location('_content_runtime_verifier',Path(__file__).resolve().with_name('verify_runtime.py'))
+_verifier=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_verifier)
+INPUTS,SOURCES,digest,inventory,verify=(_verifier.INPUTS,_verifier.SOURCES,_verifier.digest,_verifier.inventory,_verifier.verify)
+
+def package(root,python,uv,cache,output):
+    root=root.resolve();output=output.absolute()
+    if output.exists() or output.is_symlink():raise ValueError('content_package_output_exists')
+    if not all(p.is_absolute() and p.exists() for p in (python,uv,cache)) or output.parent.is_symlink():raise ValueError('content_package_inputs_invalid')
+    if not python.is_file() or not uv.is_file() or not cache.is_dir():raise ValueError('content_package_inputs_invalid')
+    before={name:digest(root/name) for name in INPUTS}
+    clean={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','UV_CACHE_DIR':str(cache),'UV_PYTHON_DOWNLOADS':'never','UV_OFFLINE':'1','PYTHONDONTWRITEBYTECODE':'1'}
+    def run(argv,environment=clean):
+        result=subprocess.run([str(x) for x in argv],cwd=root,env=environment,capture_output=True,text=True,timeout=180)
+        if result.returncode:raise ValueError('content_package_tool_failed')
+        return result.stdout.strip()
+    selected=json.loads(run([python,'-I','-B','-c','import json,sys,platform;print(json.dumps({"version":platform.python_version(),"prefix":sys.base_prefix}))']))
+    if selected['version']!='3.15.0' or run([uv,'--version']).split()[:2]!=['uv','0.13.1']:raise ValueError('content_package_tool_version_invalid')
+    output.parent.mkdir(parents=True,exist_ok=True)
+    # Failed work is retained; output is published only after complete verification.
+    work=Path(tempfile.mkdtemp(prefix='.production-content-',dir=output.parent))
+    environment=work/'environment';candidate=work/'runtime-bundle';candidate.mkdir()
+    env={**clean,'UV_PROJECT_ENVIRONMENT':str(environment)}
+    run([uv,'sync','--frozen','--no-dev','--offline','--python',python,'--project',root],env)
+    site=environment/'lib/python3.15/site-packages'
+    if not site.is_dir():raise ValueError('content_package_environment_invalid')
+    shutil.copytree(Path(selected['prefix']),candidate/'python',symlinks=True,ignore=shutil.ignore_patterns('site-packages','dist-packages','__pycache__','*.pyc'))
+    shutil.copytree(site,candidate/'site-packages',symlinks=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
+    code=candidate/'owner-code';code.mkdir()
+    for name in SOURCES:shutil.copy2(root/name,code/name)
+    if before!={name:digest(root/name) for name in INPUTS}:raise ValueError('content_package_source_changed')
+    manifest={'schema_version':1,'python_version':'3.15.0','uv_version':'0.13.1','inputs':before,'files':inventory(candidate)}
+    (candidate/'provenance.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
+    verify(root,candidate)
+    os.rename(candidate,output)
+    return manifest
+
+def main():
+    parser=argparse.ArgumentParser();parser.add_argument('--python',type=Path,required=True);parser.add_argument('--uv',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
+    try:package(Path(__file__).resolve().parents[1],args.python,args.uv,args.cache,args.output)
+    except Exception:raise SystemExit('content_runtime_packaging_failed') from None
+    print('content_runtime_packaged')
+
+if __name__=='__main__':main()
diff --git a/services/content-service/deployment/runtime.env.example b/services/content-service/deployment/runtime.env.example
--- a/services/content-service/deployment/runtime.env.example
+++ b/services/content-service/deployment/runtime.env.example
@@ -1,10 +1,13 @@
 # Copy to external per-environment secret directory as content.env; never commit real values.
 CONTENT_DATABASE_URL=REQUIRED_RESTRICTED_RUNTIME_POSTGRES_URL_WITH_SSL
-ACCESS_URL=http://access:8000
-PTS_SERVICE_KEY=REQUIRED_PTS_SERVICE_SECRET
-CONTENT_SERVICE_KEY=REQUIRED_CONTENT_SERVICE_SECRET
 CONTENT_BUCKET=pts-private
 CONTENT_S3_ENDPOINT=https://STAGING_PROJECT.supabase.co/storage/v1/s3
 CONTENT_S3_REGION=eu-west-1
 CONTENT_S3_ACCESS_KEY=REQUIRED_CONTENT_OWNER_KEY
 CONTENT_S3_SECRET_KEY=REQUIRED_CONTENT_OWNER_SECRET
+# Private mode0600 policy file mounted for the API operating UID; no browser/public route.
+CONTENT_SERVICE_POLICY_FILE=/run/secrets/content-service-policy.json
+# Optional legacy v1 import only; keep in its separately gated import execution environment.
+# PTS_IMPORT_SERVICE_KEY=EXTERNAL_LEGACY_IMPORT_SECRET
+# PTS_IMPORT_ORG_ID=EXPLICIT_LEGACY_ORGANIZATION_UUID
+# Normal release runtime env rejects IMPORT credentials; v2 uses only the policy above.
diff --git a/services/content-service/deployment/verify_runtime.py b/services/content-service/deployment/verify_runtime.py
--- a/services/content-service/deployment/verify_runtime.py
+++ b/services/content-service/deployment/verify_runtime.py
@@ -0,0 +1,43 @@
+"""Content build-only frozen runtime custody; no credentials or startup migrations."""
+import argparse
+import hashlib
+import json
+import os
+import stat
+from pathlib import Path
+
+SOURCES=('main.py','contracts.py','service_policy.py','repository.py','owned_api.py','provider.py','streaming.py','client.py','diagnostics.py')
+INPUTS=('pyproject.toml','uv.lock',*SOURCES,'deployment/verify_runtime.py','deployment/package_runtime.py','deployment/Dockerfile','deployment/Dockerfile.dockerignore')
+
+def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
+
+def inventory(root):
+    root=root.resolve();result={}
+    for folder,dirs,files in os.walk(root,followlinks=False):
+        for name in sorted(dirs+files):
+            path=Path(folder)/name;relative=path.relative_to(root).as_posix()
+            if relative=='provenance.json':continue
+            if path.is_symlink():
+                if not path.resolve(strict=True).is_relative_to(root):raise ValueError('content_bundle_link_invalid')
+                result[relative]={'link':os.readlink(path)}
+            elif path.is_file():result[relative]={'sha256':digest(path)}
+            elif not path.is_dir():raise ValueError('content_bundle_file_invalid')
+    return result
+
+def verify(root,bundle):
+    manifest=json.loads((bundle/'provenance.json').read_text())
+    if set(manifest)!={'schema_version','python_version','uv_version','inputs','files'} or manifest['schema_version']!=1 or manifest['python_version']!='3.15.0' or manifest['uv_version']!='0.13.1':raise ValueError('content_bundle_invalid')
+    if manifest['inputs']!={name:digest(root/name) for name in INPUTS} or manifest['files']!=inventory(bundle):raise ValueError('content_bundle_stale')
+    interpreter=bundle/'python/bin/python3.15'
+    required=('python/lib/python3.15/encodings/__init__.py','site-packages/fastapi/__init__.py','site-packages/uvicorn/__init__.py','site-packages/boto3/__init__.py','site-packages/botocore/__init__.py')
+    if not interpreter.is_file() or not interpreter.stat().st_mode & stat.S_IXUSR or any(not (bundle/name).is_file() for name in required):raise ValueError('content_bundle_layout_invalid')
+    for name in SOURCES:
+        packaged=bundle/'owner-code'/name
+        if not packaged.is_file() or digest(packaged)!=manifest['inputs'][name]:raise ValueError('content_bundle_owner_source_mismatch')
+    return manifest
+
+if __name__=='__main__':
+    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--bundle',type=Path,required=True);args=parser.parse_args()
+    try:verify(args.root,args.bundle)
+    except Exception:raise SystemExit('content_runtime_verification_failed') from None
+    print('content_runtime_verified')
diff --git a/services/content-service/diagnostics.py b/services/content-service/diagnostics.py
--- a/services/content-service/diagnostics.py
+++ b/services/content-service/diagnostics.py
@@ -0,0 +1,33 @@
+"""Selected Content operational observations, separate from business audit.
+
+Only fixed categories and UUID references enter this logger. No exception object or
+request/provider data is accepted. Its own handler remains active when Uvicorn's
+third-party loggers are restricted to critical errors.
+"""
+import json
+import logging
+import math
+from uuid import UUID
+
+LOGGER=logging.getLogger('agriplatform.content')
+LOGGER.setLevel(logging.INFO)
+LOGGER.propagate=False
+if not LOGGER.handlers:
+    handler=logging.StreamHandler()
+    handler.setFormatter(logging.Formatter('%(message)s'))
+    LOGGER.addHandler(handler)
+
+ACTIONS={'provider_construction','provider_preflight','transfer','teardown','audit'}
+CATEGORIES={'none','provider_unavailable','incomplete','cancelled','audit_unavailable'}
+OUTCOMES={'started','completed','failed','cancelled'}
+
+def emit(action,category,outcome,operation_id,*,content_id=None,duration_ms=0):
+    if action not in ACTIONS or category not in CATEGORIES or outcome not in OUTCOMES:
+        raise ValueError('content_diagnostic_category_invalid')
+    record={'service':'content','action':action,'error_category':category,'outcome':outcome,
+            'operation_id':str(UUID(str(operation_id))),'duration_ms':round(max(0,float(duration_ms)),3)}
+    if not math.isfinite(record['duration_ms']):record['duration_ms']=0
+    if content_id is not None:
+        try:record['content_id']=str(UUID(str(content_id)))
+        except ValueError:pass
+    LOGGER.info(json.dumps(record,sort_keys=True,separators=(',',':')))
diff --git a/services/content-service/export_openapi.py b/services/content-service/export_openapi.py
--- a/services/content-service/export_openapi.py
+++ b/services/content-service/export_openapi.py
@@ -0,0 +1,12 @@
+"""Generate owner HTTP contract from its source DTOs; no runtime/provider calls."""
+import json
+from pathlib import Path
+from main import create_app
+
+
+def export():
+    destination=Path(__file__).resolve().with_name('openapi.json')
+    destination.write_text(json.dumps(create_app().openapi(),indent=2,sort_keys=True)+'\n')
+
+
+if __name__=='__main__':export()
diff --git a/services/content-service/main.py b/services/content-service/main.py
--- a/services/content-service/main.py
+++ b/services/content-service/main.py
@@ -3,8 +3,8 @@
 import secrets
 from contextlib import contextmanager
 from uuid import UUID,uuid4
-import httpx
-from fastapi import FastAPI,Header,HTTPException
+from fastapi import FastAPI,Header,HTTPException,Request
+from fastapi.exceptions import RequestValidationError
 from fastapi.responses import JSONResponse
 from pydantic import BaseModel,Field
 from sqlalchemy import create_engine,text
@@ -30,7 +30,7 @@
         yield c
 
 
-def create_app(db=None,storage=None,verify=None):
+def create_app(db=None,storage=None,verify=None,policy=None):
     app=FastAPI(title='Private Content Service',version='1.0.0')
     db=db or create_engine(os.environ.get('CONTENT_DATABASE_URL','postgresql+psycopg://content_runtime@localhost/pts'),pool_pre_ping=True,hide_parameters=True,connect_args={'connect_timeout':5})
     def provider(): return storage or Storage()
@@ -40,23 +40,28 @@
     def import_scope(key,org):
         service(key,'import')
         if str(org)!=os.environ.get('PTS_IMPORT_ORG_ID'): raise HTTPException(403,{'code':'scope_denied'})
-    def access(token,org):
-        if verify:return verify(token,org)
-        try:
-            r=httpx.post(os.environ['ACCESS_URL'].rstrip('/')+'/v1/check',headers={'Authorization':token,'X-Service-Key':os.environ['CONTENT_SERVICE_KEY']},json={'org_id':str(org),'permission':'pts.poetry.documents'},timeout=5)
-            if r.status_code in (401,403):raise HTTPException(r.status_code,{'code':'access_denied'})
-            r.raise_for_status();data=r.json()
-            if data['org_id']!=str(org):raise ValueError()
-            return data['actor_id']
-        except (httpx.HTTPError,ValueError,KeyError):raise HTTPException(503,{'code':'access_unavailable'}) from None
     def audit(org,actor,content_id,operation):
         with scoped(db,org,actor) as c:
             c.execute(text('INSERT INTO content.events(org_id,id,content_id,operation) VALUES(:org,:id,:content,:operation)'),{'org':org,'id':uuid4(),'content':str(content_id),'operation':operation})
+    def typed_error(code,status):
+        return JSONResponse({'error_id':'content.'+code.removeprefix('content_'),'error':'Request could not be completed','details':{}},status_code=status,headers={'Cache-Control':'private, no-store'})
+    @app.exception_handler(HTTPException)
+    async def http_error(request,error):
+        if request.url.path.startswith('/v2/'):
+            code=error.detail.get('code','request_failed') if isinstance(error.detail,dict) else 'request_failed'
+            return typed_error(code,error.status_code)
+        return JSONResponse({'detail':error.detail},status_code=error.status_code,headers=error.headers)
+    @app.exception_handler(RequestValidationError)
+    async def invalid(request,error):
+        if request.url.path.startswith('/v2/'):return typed_error('request_invalid',400)
+        return JSONResponse({'detail':{'code':'request_invalid'}},status_code=422)
     @app.exception_handler(SQLAlchemyError)
-    async def unavailable(request,error):return JSONResponse({'detail':{'code':'content_unavailable'}},status_code=503)
+    async def unavailable(request,error):
+        if request.url.path.startswith('/v2/'):return typed_error('unavailable',503)
+        return JSONResponse({'detail':{'code':'content_unavailable'}},status_code=503)
     @app.middleware('http')
     async def private(request,call_next):
-        response=await call_next(request);response.headers['Cache-Control']='no-store';return response
+        response=await call_next(request);response.headers['Cache-Control']='private, no-store';return response
     @app.post('/v1/objects',response_model=Session)
     def upload(body:Upload,x_org_id:UUID=Header(),x_service_key:str=Header(default='')):
         import_scope(x_service_key,x_org_id)
@@ -90,16 +95,23 @@
         return {'content_id':content_id,'state':'ready'}
     @app.post('/v1/objects/{content_id}/read')
     def read(content_id:UUID,x_org_id:UUID=Header(),x_service_key:str=Header(default=''),authorization:str=Header(default='')):
-        service(x_service_key,'read');actor=access(authorization,x_org_id)
-        with scoped(db,x_org_id,actor) as c:
-            state=c.execute(text('SELECT state FROM content.objects WHERE id=:id'),{'id':str(content_id)}).scalar()
-        if state!='ready':raise HTTPException(404,{'code':'content_missing'})
-        try:url=provider().read(f'{x_org_id}/sealed/{content_id}')
-        except Exception:raise HTTPException(503,{'code':'document_unavailable'}) from None
-        audit(x_org_id,actor,content_id,'read_issued')
-        return {'url':url,'expires_in':300}
+        # Retained route fails closed until the owning PtS consumer is adopted.
+        raise HTTPException(410,{'code':'legacy_read_disabled'})
     @app.get('/health')
     def health():return {'status':'running'}
+    from owned_api import install
+    install(app,db,provider,policy)
+    from fastapi.openapi.utils import get_openapi
+    def openapi():
+        if app.openapi_schema is None:
+            schema=get_openapi(title=app.title,version='2.0.0',routes=app.routes)
+            for path,methods in schema['paths'].items():
+                if path.startswith('/v2/'):
+                    for operation in methods.values():
+                        if isinstance(operation,dict):operation.get('responses',{}).pop('422',None)
+            app.openapi_schema=schema
+        return app.openapi_schema
+    app.openapi=openapi
     return app
 
 app=create_app()
diff --git a/services/content-service/migrations/env.py b/services/content-service/migrations/env.py
--- a/services/content-service/migrations/env.py
+++ b/services/content-service/migrations/env.py
@@ -1,8 +1,12 @@
+"""Controlled owner migration entry point; never called by API startup."""
 import os
+import sys
+from pathlib import Path
 from alembic import context
-from sqlalchemy import create_engine, pool
-engine = create_engine(os.environ["CONTENT_MIGRATION_DATABASE_URL"], poolclass=pool.NullPool, hide_parameters=True)
-with engine.connect() as connection:
-    context.configure(connection=connection, version_table_schema="content", version_table="alembic_version", include_schemas=True, include_name=lambda name, type_, parents: type_ != "schema" or name == "content")
-    with context.begin_transaction():
-        context.run_migrations()
+from sqlalchemy import create_engine,pool
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'database-tools'))
+from owned_migration import MigrationPolicy,migration_transaction
+engine=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],poolclass=pool.NullPool,hide_parameters=True)
+with migration_transaction(engine,MigrationPolicy('content','content_migrator','content_runtime','content_operator')) as connection:
+    context.configure(connection=connection,version_table_schema='content',version_table='alembic_version',include_schemas=True,include_name=lambda name,type_,parents:type_!='schema' or name=='content')
+    with context.begin_transaction():context.run_migrations()
diff --git a/services/content-service/migrations/versions/0005_owned_content.py b/services/content-service/migrations/versions/0005_owned_content.py
--- a/services/content-service/migrations/versions/0005_owned_content.py
+++ b/services/content-service/migrations/versions/0005_owned_content.py
@@ -0,0 +1,90 @@
+"""Add typed ownership alongside unchanged legacy objects and event history."""
+from alembic import op
+revision='content_0005'
+down_revision='content_0004'
+branch_labels=None
+depends_on=None
+
+
+def upgrade():
+    op.execute('''
+    CREATE POLICY adoption_inventory_objects ON content.objects FOR SELECT TO content_migrator USING(true);
+    CREATE POLICY adoption_inventory_events ON content.events FOR SELECT TO content_migrator USING(true);
+    CREATE TABLE content.owned_objects(
+      id text PRIMARY KEY, application_id text NOT NULL CHECK(application_id ~ '^[a-z][a-z0-9-]{0,62}$'),
+      scope_kind text NOT NULL,org_id uuid,account_id uuid,
+      sha256 text NOT NULL CHECK(sha256 ~ '^[a-f0-9]{64}$'),size bigint NOT NULL CHECK(size>0 AND size<=134217728),
+      media_type text NOT NULL CHECK(media_type IN ('application/pdf','image/jpeg','image/png','text/plain','application/xml','text/html','application/json','application/octet-stream')),
+      state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','finalizing','ready','failed')),
+      claim_id uuid,provider_bucket text,provider_key text,provider_version text,provider_etag text,
+      created_at timestamptz NOT NULL DEFAULT clock_timestamp(),created_by uuid NOT NULL DEFAULT current_setting('app.actor_id')::uuid,
+      updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),updated_by uuid NOT NULL DEFAULT current_setting('app.actor_id')::uuid,
+      initiator_actor_id uuid,initiator_account_id uuid,
+      CHECK((scope_kind='application' AND org_id IS NULL AND account_id IS NULL) OR
+            (scope_kind='organization' AND org_id IS NOT NULL AND account_id IS NULL) OR
+            (scope_kind='account' AND org_id IS NULL AND account_id IS NOT NULL)),
+      CHECK((initiator_actor_id IS NULL)=(initiator_account_id IS NULL)),
+      CHECK(state<>'finalizing' OR claim_id IS NOT NULL),
+      CHECK(state<>'ready' OR (provider_bucket IS NOT NULL AND provider_key IS NOT NULL AND provider_etag IS NOT NULL)));
+    CREATE UNIQUE INDEX owned_active_hash ON content.owned_objects(application_id,scope_kind,org_id,account_id,sha256) NULLS NOT DISTINCT WHERE state<>'failed';
+    CREATE UNIQUE INDEX owned_fixed_key ON content.owned_objects(provider_bucket,provider_key) WHERE provider_key IS NOT NULL;
+    ALTER TABLE content.owned_objects ENABLE ROW LEVEL SECURITY;
+    ALTER TABLE content.owned_objects FORCE ROW LEVEL SECURITY;
+    CREATE POLICY owned_scope ON content.owned_objects USING(
+      application_id=current_setting('app.content_app',true) AND scope_kind=current_setting('app.content_kind',true)
+      AND coalesce(org_id::text,'')=current_setting('app.content_org',true)
+      AND coalesce(account_id::text,'')=current_setting('app.content_account',true)) WITH CHECK(
+      application_id=current_setting('app.content_app',true) AND scope_kind=current_setting('app.content_kind',true)
+      AND coalesce(org_id::text,'')=current_setting('app.content_org',true)
+      AND coalesce(account_id::text,'')=current_setting('app.content_account',true));
+    CREATE POLICY migration_inventory ON content.owned_objects FOR SELECT TO content_migrator USING(true);
+    CREATE FUNCTION content.protect_owned() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
+      IF TG_OP='DELETE' THEN RAISE EXCEPTION 'immutable_content_identity'; END IF;
+      IF TG_OP='UPDATE' THEN
+        IF (NEW.id,NEW.application_id,NEW.scope_kind,NEW.org_id,NEW.account_id,NEW.sha256,NEW.size,NEW.media_type,NEW.created_at,NEW.created_by,NEW.initiator_actor_id,NEW.initiator_account_id)
+           IS DISTINCT FROM (OLD.id,OLD.application_id,OLD.scope_kind,OLD.org_id,OLD.account_id,OLD.sha256,OLD.size,OLD.media_type,OLD.created_at,OLD.created_by,OLD.initiator_actor_id,OLD.initiator_account_id)
+           OR OLD.state IN ('ready','failed') OR (OLD.state='pending' AND NEW.state<>'finalizing')
+           OR (OLD.state='finalizing' AND NEW.state NOT IN ('ready','failed'))
+           OR (NEW.state='failed' AND current_user<>'content_migrator') THEN RAISE EXCEPTION 'immutable_content_identity'; END IF;
+      END IF;
+      IF TG_OP='INSERT' AND current_user<>'content_migrator' AND (NEW.state<>'pending' OR NEW.claim_id IS NOT NULL OR NEW.provider_key IS NOT NULL OR NEW.provider_bucket IS NOT NULL OR NEW.provider_version IS NOT NULL OR NEW.provider_etag IS NOT NULL) THEN RAISE EXCEPTION 'publication_requires_verification'; END IF;
+      IF NEW.state<>'ready' AND (NEW.provider_bucket IS NOT NULL OR NEW.provider_key IS NOT NULL OR NEW.provider_version IS NOT NULL OR NEW.provider_etag IS NOT NULL) THEN RAISE EXCEPTION 'publication_requires_verification'; END IF;
+      IF TG_OP='UPDATE' AND OLD.state='finalizing' AND NEW.claim_id IS DISTINCT FROM OLD.claim_id THEN RAISE EXCEPTION 'immutable_finalization_claim'; END IF;
+      NEW.updated_at=clock_timestamp();NEW.updated_by=current_setting('app.actor_id')::uuid;
+      IF TG_OP='INSERT' THEN NEW.created_at=clock_timestamp();NEW.created_by=current_setting('app.actor_id')::uuid; END IF;
+      RETURN NEW;
+    END $$;
+    CREATE TRIGGER protect_owned BEFORE INSERT OR UPDATE OR DELETE ON content.owned_objects FOR EACH ROW EXECUTE FUNCTION content.protect_owned();
+    CREATE TABLE content.owned_events(
+      id uuid PRIMARY KEY,content_id text NOT NULL REFERENCES content.owned_objects(id),
+      event_type text NOT NULL,event_version int NOT NULL DEFAULT 1 CHECK(event_version=1),
+      operation_id uuid NOT NULL,executor_actor_id uuid NOT NULL DEFAULT current_setting('app.actor_id')::uuid,
+      initiator_actor_id uuid,initiator_account_id uuid,created_at timestamptz NOT NULL DEFAULT clock_timestamp());
+    ALTER TABLE content.owned_events ENABLE ROW LEVEL SECURITY;
+    ALTER TABLE content.owned_events FORCE ROW LEVEL SECURITY;
+    CREATE POLICY owned_event_scope ON content.owned_events USING(EXISTS(SELECT 1 FROM content.owned_objects o WHERE o.id=content_id)) WITH CHECK(EXISTS(SELECT 1 FROM content.owned_objects o WHERE o.id=content_id) AND executor_actor_id=current_setting('app.actor_id')::uuid);
+    CREATE FUNCTION content.attribute_owned_event() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
+      NEW.executor_actor_id=current_setting('app.actor_id')::uuid;NEW.created_at=clock_timestamp();RETURN NEW;
+    END $$;
+    CREATE TRIGGER attribute_owned_event BEFORE INSERT ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.attribute_owned_event();
+    CREATE FUNCTION content.immutable_owned_evidence() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'immutable_content_evidence'; END $$;
+    CREATE TRIGGER immutable_owned_events BEFORE UPDATE OR DELETE ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.immutable_owned_evidence();
+    CREATE TABLE content.legacy_adoptions(
+      source_org_id uuid NOT NULL,source_content_id text NOT NULL,content_id text NOT NULL UNIQUE REFERENCES content.owned_objects(id),
+      manifest_sha256 text NOT NULL,source_associations jsonb NOT NULL,source_created_by text NOT NULL,
+      source_created_at timestamptz NOT NULL,adopted_at timestamptz NOT NULL DEFAULT clock_timestamp(),
+      adopted_by uuid NOT NULL DEFAULT current_setting('app.actor_id')::uuid,
+      PRIMARY KEY(source_org_id,source_content_id),FOREIGN KEY(source_org_id,source_content_id) REFERENCES content.objects(org_id,id));
+    ALTER TABLE content.legacy_adoptions ENABLE ROW LEVEL SECURITY;ALTER TABLE content.legacy_adoptions FORCE ROW LEVEL SECURITY;
+    CREATE POLICY migration_adoption ON content.legacy_adoptions TO content_migrator USING(true) WITH CHECK(true);
+    CREATE TRIGGER immutable_adoption BEFORE UPDATE OR DELETE ON content.legacy_adoptions FOR EACH ROW EXECUTE FUNCTION content.immutable_owned_evidence();
+    GRANT SELECT,INSERT ON content.owned_objects TO content_runtime;
+    GRANT UPDATE(state,claim_id,provider_bucket,provider_key,provider_version,provider_etag) ON content.owned_objects TO content_runtime;
+    GRANT INSERT ON content.owned_events TO content_runtime;
+    REVOKE ALL ON content.legacy_adoptions FROM PUBLIC,content_runtime;
+    REVOKE ALL ON content.alembic_version FROM PUBLIC,content_runtime;
+    ''')
+
+
+def downgrade():
+    raise RuntimeError('Forward recovery required; preserve published bytes and adoption evidence')
diff --git a/services/content-service/openapi.json b/services/content-service/openapi.json
--- a/services/content-service/openapi.json
+++ b/services/content-service/openapi.json
@@ -0,0 +1,1738 @@
+{
+  "components": {
+    "schemas": {
+      "ContentErrorResponse": {
+        "additionalProperties": false,
+        "properties": {
+          "details": {
+            "additionalProperties": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "integer"
+                }
+              ]
+            },
+            "title": "Details",
+            "type": "object"
+          },
+          "error": {
+            "title": "Error",
+            "type": "string"
+          },
+          "error_id": {
+            "title": "Error Id",
+            "type": "string"
+          }
+        },
+        "required": [
+          "error_id",
+          "error"
+        ],
+        "title": "ContentErrorResponse",
+        "type": "object"
+      },
+      "ContentMetadata": {
+        "additionalProperties": false,
+        "properties": {
+          "account_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Account Id"
+          },
+          "application_id": {
+            "title": "Application Id",
+            "type": "string"
+          },
+          "id": {
+            "format": "uuid",
+            "title": "Id",
+            "type": "string"
+          },
+          "media_type": {
+            "title": "Media Type",
+            "type": "string"
+          },
+          "org_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Org Id"
+          },
+          "scope_kind": {
+            "enum": [
+              "application",
+              "organization",
+              "account"
+            ],
+            "title": "Scope Kind",
+            "type": "string"
+          },
+          "sha256": {
+            "title": "Sha256",
+            "type": "string"
+          },
+          "size": {
+            "title": "Size",
+            "type": "integer"
+          },
+          "state": {
+            "enum": [
+              "pending",
+              "finalizing",
+              "ready",
+              "failed"
+            ],
+            "title": "State",
+            "type": "string"
+          }
+        },
+        "required": [
+          "id",
+          "application_id",
+          "scope_kind",
+          "sha256",
+          "size",
+          "media_type",
+          "state"
+        ],
+        "title": "ContentMetadata",
+        "type": "object"
+      },
+      "ContentSession": {
+        "additionalProperties": false,
+        "properties": {
+          "account_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Account Id"
+          },
+          "application_id": {
+            "title": "Application Id",
+            "type": "string"
+          },
+          "expires_in": {
+            "anyOf": [
+              {
+                "type": "integer"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Expires In"
+          },
+          "id": {
+            "format": "uuid",
+            "title": "Id",
+            "type": "string"
+          },
+          "media_type": {
+            "title": "Media Type",
+            "type": "string"
+          },
+          "org_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Org Id"
+          },
+          "scope_kind": {
+            "enum": [
+              "application",
+              "organization",
+              "account"
+            ],
+            "title": "Scope Kind",
+            "type": "string"
+          },
+          "sha256": {
+            "title": "Sha256",
+            "type": "string"
+          },
+          "size": {
+            "title": "Size",
+            "type": "integer"
+          },
+          "state": {
+            "enum": [
+              "pending",
+              "finalizing",
+              "ready",
+              "failed"
+            ],
+            "title": "State",
+            "type": "string"
+          },
+          "url": {
+            "anyOf": [
+              {
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Url"
+          }
+        },
+        "required": [
+          "id",
+          "application_id",
+          "scope_kind",
+          "sha256",
+          "size",
+          "media_type",
+          "state"
+        ],
+        "title": "ContentSession",
+        "type": "object"
+      },
+      "CreateContent": {
+        "additionalProperties": false,
+        "properties": {
+          "media_type": {
+            "enum": [
+              "application/pdf",
+              "image/jpeg",
+              "image/png",
+              "text/plain",
+              "application/xml",
+              "text/html",
+              "application/json",
+              "application/octet-stream"
+            ],
+            "title": "Media Type",
+            "type": "string"
+          },
+          "owner": {
+            "$ref": "#/components/schemas/Owner"
+          },
+          "sha256": {
+            "pattern": "^[a-f0-9]{64}$",
+            "title": "Sha256",
+            "type": "string"
+          },
+          "size": {
+            "exclusiveMinimum": 0.0,
+            "maximum": 134217728.0,
+            "title": "Size",
+            "type": "integer"
+          }
+        },
+        "required": [
+          "owner",
+          "sha256",
+          "size",
+          "media_type"
+        ],
+        "title": "CreateContent",
+        "type": "object"
+      },
+      "HTTPValidationError": {
+        "properties": {
+          "detail": {
+            "items": {
+              "$ref": "#/components/schemas/ValidationError"
+            },
+            "title": "Detail",
+            "type": "array"
+          }
+        },
+        "title": "HTTPValidationError",
+        "type": "object"
+      },
+      "Owner": {
+        "additionalProperties": false,
+        "properties": {
+          "account_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Account Id"
+          },
+          "application_id": {
+            "pattern": "^[a-z][a-z0-9-]{0,62}$",
+            "title": "Application Id",
+            "type": "string"
+          },
+          "kind": {
+            "enum": [
+              "application",
+              "organization",
+              "account"
+            ],
+            "title": "Kind",
+            "type": "string"
+          },
+          "org_id": {
+            "anyOf": [
+              {
+                "format": "uuid",
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Org Id"
+          }
+        },
+        "required": [
+          "application_id",
+          "kind"
+        ],
+        "title": "Owner",
+        "type": "object"
+      },
+      "OwnerCommand": {
+        "additionalProperties": false,
+        "properties": {
+          "owner": {
+            "$ref": "#/components/schemas/Owner"
+          }
+        },
+        "required": [
+          "owner"
+        ],
+        "title": "OwnerCommand",
+        "type": "object"
+      },
+      "Session": {
+        "properties": {
+          "content_id": {
+            "format": "uuid",
+            "title": "Content Id",
+            "type": "string"
+          },
+          "expires_in": {
+            "anyOf": [
+              {
+                "type": "integer"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Expires In"
+          },
+          "media_type": {
+            "anyOf": [
+              {
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Media Type"
+          },
+          "state": {
+            "title": "State",
+            "type": "string"
+          },
+          "url": {
+            "anyOf": [
+              {
+                "type": "string"
+              },
+              {
+                "type": "null"
+              }
+            ],
+            "title": "Url"
+          }
+        },
+        "required": [
+          "content_id",
+          "state"
+        ],
+        "title": "Session",
+        "type": "object"
+      },
+      "Upload": {
+        "properties": {
+          "media_type": {
+            "pattern": "^(application/pdf|image/jpeg|image/png|text/plain|application/xml|text/html|application/json|application/octet-stream)$",
+            "title": "Media Type",
+            "type": "string"
+          },
+          "sha256": {
+            "pattern": "^[a-f0-9]{64}$",
+            "title": "Sha256",
+            "type": "string"
+          },
+          "size": {
+            "exclusiveMinimum": 0.0,
+            "maximum": 134217728.0,
+            "title": "Size",
+            "type": "integer"
+          }
+        },
+        "required": [
+          "sha256",
+          "size",
+          "media_type"
+        ],
+        "title": "Upload",
+        "type": "object"
+      },
+      "ValidationError": {
+        "properties": {
+          "ctx": {
+            "title": "Context",
+            "type": "object"
+          },
+          "input": {
+            "title": "Input"
+          },
+          "loc": {
+            "items": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "integer"
+                }
+              ]
+            },
+            "title": "Location",
+            "type": "array"
+          },
+          "msg": {
+            "title": "Message",
+            "type": "string"
+          },
+          "type": {
+            "title": "Error Type",
+            "type": "string"
+          }
+        },
+        "required": [
+          "loc",
+          "msg",
+          "type"
+        ],
+        "title": "ValidationError",
+        "type": "object"
+      }
+    }
+  },
+  "info": {
+    "title": "Private Content Service",
+    "version": "2.0.0"
+  },
+  "openapi": "3.1.0",
+  "paths": {
+    "/health": {
+      "get": {
+        "operationId": "health_health_get",
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {}
+              }
+            },
+            "description": "Successful Response"
+          }
+        },
+        "summary": "Health"
+      }
+    },
+    "/v1/objects": {
+      "post": {
+        "operationId": "upload_v1_objects_post",
+        "parameters": [
+          {
+            "in": "header",
+            "name": "x-org-id",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "X-Org-Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          }
+        ],
+        "requestBody": {
+          "content": {
+            "application/json": {
+              "schema": {
+                "$ref": "#/components/schemas/Upload"
+              }
+            }
+          },
+          "required": true
+        },
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/Session"
+                }
+              }
+            },
+            "description": "Successful Response"
+          },
+          "422": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/HTTPValidationError"
+                }
+              }
+            },
+            "description": "Validation Error"
+          }
+        },
+        "summary": "Upload"
+      }
+    },
+    "/v1/objects/{content_id}/finalize": {
+      "post": {
+        "operationId": "finalize_v1_objects__content_id__finalize_post",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "content_id",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Content Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "x-org-id",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "X-Org-Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          }
+        ],
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/Session"
+                }
+              }
+            },
+            "description": "Successful Response"
+          },
+          "422": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/HTTPValidationError"
+                }
+              }
+            },
+            "description": "Validation Error"
+          }
+        },
+        "summary": "Finalize"
+      }
+    },
+    "/v1/objects/{content_id}/read": {
+      "post": {
+        "operationId": "read_v1_objects__content_id__read_post",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "content_id",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Content Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "x-org-id",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "X-Org-Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "in": "header",
+            "name": "authorization",
+            "required": false,
+            "schema": {
+              "default": "",
+              "title": "Authorization",
+              "type": "string"
+            }
+          }
+        ],
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {}
+              }
+            },
+            "description": "Successful Response"
+          },
+          "422": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/HTTPValidationError"
+                }
+              }
+            },
+            "description": "Validation Error"
+          }
+        },
+        "summary": "Read"
+      }
+    },
+    "/v2/objects": {
+      "post": {
+        "operationId": "create_v2_objects_post",
+        "parameters": [
+          {
+            "description": "Restricted server service credential",
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "description": "Restricted server service credential",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Asserted initiator UUID; paired with account",
+            "in": "header",
+            "name": "x-initiator-actor-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Asserted initiator UUID; paired with account",
+              "title": "X-Initiator-Actor-Id"
+            }
+          },
+          {
+            "description": "Verified initiating account UUID; paired with actor",
+            "in": "header",
+            "name": "x-initiator-account-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Verified initiating account UUID; paired with actor",
+              "title": "X-Initiator-Account-Id"
+            }
+          },
+          {
+            "description": "Operation UUID; generated if omitted",
+            "in": "header",
+            "name": "x-operation-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Operation UUID; generated if omitted",
+              "title": "X-Operation-Id"
+            }
+          }
+        ],
+        "requestBody": {
+          "content": {
+            "application/json": {
+              "schema": {
+                "$ref": "#/components/schemas/CreateContent"
+              }
+            }
+          },
+          "required": true
+        },
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentSession"
+                }
+              }
+            },
+            "description": "Successful Response"
+          },
+          "400": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "403": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "404": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "409": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "416": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "429": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "503": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          }
+        },
+        "summary": "Create"
+      }
+    },
+    "/v2/objects/{identity}": {
+      "get": {
+        "operationId": "get_v2_objects__identity__get",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "identity",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Identity",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "application_id",
+            "required": true,
+            "schema": {
+              "title": "Application Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "kind",
+            "required": true,
+            "schema": {
+              "title": "Kind",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "org_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Org Id"
+            }
+          },
+          {
+            "in": "query",
+            "name": "account_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Account Id"
+            }
+          },
+          {
+            "description": "Restricted server service credential",
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "description": "Restricted server service credential",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Asserted initiator UUID; paired with account",
+            "in": "header",
+            "name": "x-initiator-actor-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Asserted initiator UUID; paired with account",
+              "title": "X-Initiator-Actor-Id"
+            }
+          },
+          {
+            "description": "Verified initiating account UUID; paired with actor",
+            "in": "header",
+            "name": "x-initiator-account-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Verified initiating account UUID; paired with actor",
+              "title": "X-Initiator-Account-Id"
+            }
+          },
+          {
+            "description": "Operation UUID; generated if omitted",
+            "in": "header",
+            "name": "x-operation-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Operation UUID; generated if omitted",
+              "title": "X-Operation-Id"
+            }
+          }
+        ],
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentMetadata"
+                }
+              }
+            },
+            "description": "Successful Response"
+          },
+          "400": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "403": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "404": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "409": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "416": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "429": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "503": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          }
+        },
+        "summary": "Get"
+      }
+    },
+    "/v2/objects/{identity}/bytes": {
+      "get": {
+        "operationId": "read_owned_content",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "identity",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Identity",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "application_id",
+            "required": true,
+            "schema": {
+              "title": "Application Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "kind",
+            "required": true,
+            "schema": {
+              "title": "Kind",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "org_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Org Id"
+            }
+          },
+          {
+            "in": "query",
+            "name": "account_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Account Id"
+            }
+          },
+          {
+            "description": "One bounded, open or suffix byte range",
+            "in": "header",
+            "name": "range",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "One bounded, open or suffix byte range",
+              "title": "Range"
+            }
+          },
+          {
+            "description": "Strong representation ETag; mismatch returns full bytes",
+            "in": "header",
+            "name": "if-range",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Strong representation ETag; mismatch returns full bytes",
+              "title": "If-Range"
+            }
+          },
+          {
+            "description": "Restricted server service credential",
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "description": "Restricted server service credential",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Asserted initiator UUID; paired with account",
+            "in": "header",
+            "name": "x-initiator-actor-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Asserted initiator UUID; paired with account",
+              "title": "X-Initiator-Actor-Id"
+            }
+          },
+          {
+            "description": "Verified initiating account UUID; paired with actor",
+            "in": "header",
+            "name": "x-initiator-account-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Verified initiating account UUID; paired with actor",
+              "title": "X-Initiator-Account-Id"
+            }
+          },
+          {
+            "description": "Operation UUID; generated if omitted",
+            "in": "header",
+            "name": "x-operation-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Operation UUID; generated if omitted",
+              "title": "X-Operation-Id"
+            }
+          }
+        ],
+        "responses": {
+          "200": {
+            "content": {
+              "application/octet-stream": {
+                "schema": {
+                  "format": "binary",
+                  "type": "string"
+                }
+              }
+            },
+            "description": "Exact private representation"
+          },
+          "206": {
+            "content": {
+              "application/octet-stream": {
+                "schema": {
+                  "format": "binary",
+                  "type": "string"
+                }
+              }
+            },
+            "description": "Single range of exact private representation"
+          },
+          "400": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "403": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "404": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "409": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "416": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "429": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "503": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          }
+        },
+        "summary": "Read"
+      },
+      "head": {
+        "operationId": "head_owned_content",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "identity",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Identity",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "application_id",
+            "required": true,
+            "schema": {
+              "title": "Application Id",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "kind",
+            "required": true,
+            "schema": {
+              "title": "Kind",
+              "type": "string"
+            }
+          },
+          {
+            "in": "query",
+            "name": "org_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Org Id"
+            }
+          },
+          {
+            "in": "query",
+            "name": "account_id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "format": "uuid",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Account Id"
+            }
+          },
+          {
+            "description": "One bounded, open or suffix byte range",
+            "in": "header",
+            "name": "range",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "One bounded, open or suffix byte range",
+              "title": "Range"
+            }
+          },
+          {
+            "description": "Strong representation ETag; mismatch returns full bytes",
+            "in": "header",
+            "name": "if-range",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Strong representation ETag; mismatch returns full bytes",
+              "title": "If-Range"
+            }
+          },
+          {
+            "description": "Restricted server service credential",
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "description": "Restricted server service credential",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Asserted initiator UUID; paired with account",
+            "in": "header",
+            "name": "x-initiator-actor-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Asserted initiator UUID; paired with account",
+              "title": "X-Initiator-Actor-Id"
+            }
+          },
+          {
+            "description": "Verified initiating account UUID; paired with actor",
+            "in": "header",
+            "name": "x-initiator-account-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Verified initiating account UUID; paired with actor",
+              "title": "X-Initiator-Account-Id"
+            }
+          },
+          {
+            "description": "Operation UUID; generated if omitted",
+            "in": "header",
+            "name": "x-operation-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Operation UUID; generated if omitted",
+              "title": "X-Operation-Id"
+            }
+          }
+        ],
+        "responses": {
+          "200": {
+            "description": "Successful Response"
+          },
+          "400": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "403": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "404": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "409": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "416": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "429": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "503": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          }
+        },
+        "summary": "Read"
+      }
+    },
+    "/v2/objects/{identity}/finalize": {
+      "post": {
+        "operationId": "finalize_v2_objects__identity__finalize_post",
+        "parameters": [
+          {
+            "in": "path",
+            "name": "identity",
+            "required": true,
+            "schema": {
+              "format": "uuid",
+              "title": "Identity",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Restricted server service credential",
+            "in": "header",
+            "name": "x-service-key",
+            "required": false,
+            "schema": {
+              "default": "",
+              "description": "Restricted server service credential",
+              "title": "X-Service-Key",
+              "type": "string"
+            }
+          },
+          {
+            "description": "Asserted initiator UUID; paired with account",
+            "in": "header",
+            "name": "x-initiator-actor-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Asserted initiator UUID; paired with account",
+              "title": "X-Initiator-Actor-Id"
+            }
+          },
+          {
+            "description": "Verified initiating account UUID; paired with actor",
+            "in": "header",
+            "name": "x-initiator-account-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Verified initiating account UUID; paired with actor",
+              "title": "X-Initiator-Account-Id"
+            }
+          },
+          {
+            "description": "Operation UUID; generated if omitted",
+            "in": "header",
+            "name": "x-operation-id",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "description": "Operation UUID; generated if omitted",
+              "title": "X-Operation-Id"
+            }
+          }
+        ],
+        "requestBody": {
+          "content": {
+            "application/json": {
+              "schema": {
+                "$ref": "#/components/schemas/OwnerCommand"
+              }
+            }
+          },
+          "required": true
+        },
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentMetadata"
+                }
+              }
+            },
+            "description": "Successful Response"
+          },
+          "400": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "403": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "404": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "409": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "416": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "429": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          },
+          "503": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/ContentErrorResponse"
+                }
+              }
+            },
+            "description": "Safe typed Content error"
+          }
+        },
+        "summary": "Finalize"
+      }
+    }
+  }
+}
diff --git a/services/content-service/owned_api.py b/services/content-service/owned_api.py
--- a/services/content-service/owned_api.py
+++ b/services/content-service/owned_api.py
@@ -0,0 +1,92 @@
+"""Authenticated owner API: no cookies, provider links on reads or user ACL engine."""
+import os
+import time
+from uuid import UUID,uuid4
+from fastapi import APIRouter,Depends,Header,HTTPException,Query,Request
+from starlette.concurrency import run_in_threadpool
+from starlette.responses import Response
+from contracts import Owner,CreateContent,OwnerCommand,ContentMetadata,ContentSession,ContentErrorResponse
+from repository import Repository
+from service_policy import ServicePolicy
+from diagnostics import emit
+
+
+def install(app,db,provider,policy=None):
+    repository=Repository(db)
+    errors={status:{'model':ContentErrorResponse,'description':'Safe typed Content error'} for status in (400,403,404,409,416,429,503)}
+    async def declared_service_headers(
+        x_service_key:str=Header(default='',description='Restricted server service credential'),
+        x_initiator_actor_id:str|None=Header(default=None,description='Asserted initiator UUID; paired with account'),
+        x_initiator_account_id:str|None=Header(default=None,description='Verified initiating account UUID; paired with actor'),
+        x_operation_id:str|None=Header(default=None,description='Operation UUID; generated if omitted')):
+        pass
+    router=APIRouter(prefix='/v2/objects',responses=errors,dependencies=[Depends(declared_service_headers)])
+
+    def authority(request,owner,operation):
+        selected=policy
+        if selected is None:
+            try:selected=ServicePolicy.load(os.environ['CONTENT_SERVICE_POLICY_FILE'])
+            except (OSError,ValueError,KeyError):raise HTTPException(503,{'code':'content_policy_unavailable'}) from None
+        caller=selected.authorize(request.headers.get('x-service-key',''),operation,owner)
+        try:
+            actor=UUID(request.headers['x-initiator-actor-id']) if 'x-initiator-actor-id' in request.headers else None
+            account=UUID(request.headers['x-initiator-account-id']) if 'x-initiator-account-id' in request.headers else None
+            operation_id=UUID(request.headers['x-operation-id']) if 'x-operation-id' in request.headers else uuid4()
+        except ValueError:raise HTTPException(400,{'code':'initiator_evidence_invalid'}) from None
+        if (actor is None)!=(account is None):raise HTTPException(400,{'code':'initiator_evidence_invalid'})
+        return caller,actor,account,operation_id
+
+    def metadata(row):
+        return {key:row[key] for key in ('id','application_id','scope_kind','org_id','account_id','sha256','size','media_type','state')}
+
+    @router.post('',response_model=ContentSession,response_model_exclude_none=True)
+    def create(body:CreateContent,request:Request):
+        caller,actor,account,operation=authority(request,body.owner,'create')
+        row=repository.create(body,caller,operation,actor,account)
+        result=metadata(row)
+        if row['state']=='pending':
+            try:result.update(url=provider().upload('owned/staging/'+row['id'],row['media_type']),expires_in=900)
+            except Exception:raise HTTPException(503,{'code':'upload_unavailable'}) from None
+        elif row['state']=='finalizing':raise HTTPException(409,{'code':'finalization_in_progress'})
+        return result
+
+    @router.post('/{identity}/finalize',response_model=ContentMetadata)
+    def finalize(identity:UUID,body:OwnerCommand,request:Request):
+        caller,actor,account,operation=authority(request,body.owner,'finalize')
+        row,claim=repository.claim(body.owner,caller,identity,operation,actor,account)
+        if claim is not None:
+            try:
+                locator=provider().seal_candidate('owned/staging/'+str(identity),'owned/sealed/'+str(identity)+'/'+str(claim),row['sha256'],row['size'],row['media_type'])
+            except Exception:raise HTTPException(503,{'code':'finalization_requires_recovery'}) from None
+            repository.publish(body.owner,caller,identity,claim,locator,operation,actor,account)
+            row=repository.get(body.owner,caller,identity)
+        return metadata(row)
+
+    def requested_owner(application_id,kind,org_id,account_id):
+        try:return Owner(application_id=application_id,kind=kind,org_id=org_id,account_id=account_id)
+        except ValueError:raise HTTPException(400,{'code':'owner_scope_invalid'}) from None
+
+    @router.get('/{identity}',response_model=ContentMetadata)
+    def get(identity:UUID,request:Request,application_id:str,kind:str,org_id:UUID|None=None,account_id:UUID|None=None):
+        owner=requested_owner(application_id,kind,org_id,account_id)
+        caller,actor,account,operation=authority(request,owner,'metadata')
+        return metadata(repository.get(owner,caller,identity))
+
+    @router.head('/{identity}/bytes',operation_id='head_owned_content',response_class=Response)
+    @router.get('/{identity}/bytes',operation_id='read_owned_content',response_class=Response,responses={200:{'description':'Exact private representation','content':{'application/octet-stream':{'schema':{'type':'string','format':'binary'}}}},206:{'description':'Single range of exact private representation','content':{'application/octet-stream':{'schema':{'type':'string','format':'binary'}}}}})
+    async def read(identity:UUID,request:Request,application_id:str,kind:str,org_id:UUID|None=None,account_id:UUID|None=None,
+                   range:str|None=Header(default=None,description='One bounded, open or suffix byte range'),
+                   if_range:str|None=Header(default=None,description='Strong representation ETag; mismatch returns full bytes')):
+        owner=requested_owner(application_id,kind,org_id,account_id)
+        caller,actor,account,operation=authority(request,owner,'read')
+        row=await run_in_threadpool(repository.get,owner,caller,identity,True)
+        async def audit(event):
+            await run_in_threadpool(repository.observe,owner,caller,identity,event,operation,actor,account)
+        from streaming import prepare
+        started=time.monotonic()
+        try:storage=provider()
+        except Exception:
+            emit('provider_construction','provider_unavailable','failed',operation,content_id=identity,duration_ms=(time.monotonic()-started)*1000)
+            raise HTTPException(503,{'code':'provider_unavailable'}) from None
+        return await prepare(request,row,storage,caller_account=account,presentation='attachment',filename=None,audit=audit,operation_id=operation)
+    app.include_router(router)
diff --git a/services/content-service/provider.py b/services/content-service/provider.py
--- a/services/content-service/provider.py
+++ b/services/content-service/provider.py
@@ -33,3 +33,65 @@
                 digest.update(chunk)
         finally: obj['Body'].close()
         if read!=size or digest.hexdigest()!=sha256: raise ValueError('content_hash_mismatch')
+
+    def verify_candidate(self,key,sha256,size,media_type):
+        """Verify the already-copied candidate; reconciliation never copies again."""
+        import codecs
+        obj=self.client.get_object(Bucket=self.bucket,Key=key)
+        digest=hashlib.sha256();read=0;prefix=b'';deadline=time.monotonic()+180
+        decoder=codecs.getincrementaldecoder('utf-8')() if media_type in ('text/plain','application/xml','text/html','application/json') else None
+        try:
+            if obj['ContentLength']!=size:raise ValueError('content_size_mismatch')
+            while chunk:=obj['Body'].read(1024*1024):
+                read+=len(chunk)
+                if read>size or time.monotonic()>deadline:raise ValueError('content_verification_failed')
+                if len(prefix)<512:prefix+=chunk[:512-len(prefix)]
+                if decoder:decoder.decode(chunk)
+                digest.update(chunk)
+            if decoder:decoder.decode(b'',final=True)
+            if read!=size or digest.hexdigest()!=sha256:raise ValueError('content_hash_mismatch')
+            valid=(media_type=='application/octet-stream' or media_type=='application/pdf' and prefix.startswith(b'%PDF-')
+                or media_type=='image/png' and prefix.startswith(b'\x89PNG\r\n\x1a\n')
+                or media_type=='image/jpeg' and prefix.startswith(b'\xff\xd8\xff')
+                or media_type=='text/plain'
+                or media_type in ('application/xml','text/html') and prefix.lstrip(b'\xef\xbb\xbf \t\r\n').startswith(b'<')
+                or media_type=='application/json' and prefix.lstrip().startswith((b'{',b'[')))
+            if not valid:raise ValueError('content_media_mismatch')
+            etag=obj.get('ETag')
+            if not isinstance(etag,str) or not 2<=len(etag)<=256 or '\r' in etag or '\n' in etag:raise ValueError('content_identity_missing')
+            version=obj.get('VersionId')
+            if version=='null':version=None
+            return {'bucket':self.bucket,'key':key,'version_id':version,'etag':etag}
+        finally:obj['Body'].close()
+
+    def seal_candidate(self,staging,key,sha256,size,media_type):
+        """A claim's unique candidate is written once, then verified before publication."""
+        try:self.client.head_object(Bucket=self.bucket,Key=key)
+        except ClientError as error:
+            if str(error.response.get('Error',{}).get('Code')) not in ('404','NoSuchKey','NotFound'):raise
+        else:raise ValueError('content_candidate_already_exists')
+        self.client.copy_object(Bucket=self.bucket,Key=key,CopySource={'Bucket':self.bucket,'Key':staging})
+        return self.verify_candidate(key,sha256,size,media_type)
+
+    def open_fixed(self,locator,start=None,end=None):
+        if locator['bucket']!=self.bucket:raise ValueError('content_provider_binding_invalid')
+        parameters={'Bucket':self.bucket,'Key':locator['key'],'IfMatch':locator['etag']}
+        if locator.get('version_id'):parameters['VersionId']=locator['version_id']
+        if start is not None:parameters['Range']=f'bytes={start}-{end}'
+        return self.client.get_object(**parameters)
+
+    def open_fixed_async(self,locator,start=None,end=None):
+        """Internal capability only; it is never returned, redirected or logged."""
+        from contextlib import asynccontextmanager
+        import httpx
+        if locator['bucket']!=self.bucket:raise ValueError('content_provider_binding_invalid')
+        params={'Bucket':self.bucket,'Key':locator['key'],'IfMatch':locator['etag']}
+        headers={'If-Match':locator['etag']}
+        if locator.get('version_id'):params['VersionId']=locator['version_id']
+        if start is not None:params['Range']=headers['Range']=f'bytes={start}-{end}'
+        url=self.client.generate_presigned_url('get_object',Params=params,ExpiresIn=900)
+        @asynccontextmanager
+        async def opened():
+            async with httpx.AsyncClient(timeout=httpx.Timeout(connect=5,read=30,write=30,pool=5),follow_redirects=False,trust_env=False) as client:
+                async with client.stream('GET',url,headers=headers) as response:yield response
+        return opened()
diff --git a/services/content-service/pyproject.toml b/services/content-service/pyproject.toml
--- a/services/content-service/pyproject.toml
+++ b/services/content-service/pyproject.toml
@@ -0,0 +1,12 @@
+[project]
+name = "agriplatform-content"
+version = "0.1.0"
+requires-python = "==3.15.*"
+dependencies = ["fastapi==0.143.0", "uvicorn==0.54.0", "pydantic==2.14.1", "SQLAlchemy==2.1.4", "psycopg[binary]==3.3.6", "alembic==1.20.0", "rfc8785==0.1.4", "httpx==0.28.1", "boto3==1.40.35"]
+
+[dependency-groups]
+dev = ["pytest==9.1.1"]
+
+[tool.uv]
+required-version = "==0.13.1"
+package = false
diff --git a/services/content-service/recovery_cli.py b/services/content-service/recovery_cli.py
--- a/services/content-service/recovery_cli.py
+++ b/services/content-service/recovery_cli.py
@@ -0,0 +1,42 @@
+"""Explicit migration-only finalization recovery after stopping the old executor."""
+import argparse
+import os
+from pathlib import Path
+from uuid import UUID
+
+from contracts import Owner
+from adoption import fail_finalization,reconcile_finalization
+
+
+def parser():
+    result=argparse.ArgumentParser(description=__doc__)
+    result.add_argument('outcome',choices=('publish','fail'))
+    result.add_argument('--owner',type=Path,required=True,help='Closed typed owner JSON file')
+    result.add_argument('--content-id',type=UUID,required=True)
+    result.add_argument('--claim-id',type=UUID,required=True)
+    result.add_argument('--executor-actor-id',type=UUID,required=True)
+    result.add_argument('--operation-id',type=UUID,required=True)
+    result.add_argument('--evidence-sha256',required=True)
+    result.add_argument('--executor-stopped-confirmed',action='store_true',required=True)
+    return result
+
+
+def main():
+    args=parser().parse_args()
+    db=None
+    try:
+        owner=Owner.model_validate_json(args.owner.read_text())
+        from sqlalchemy import create_engine
+        db=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],hide_parameters=True,connect_args={'connect_timeout':5})
+        values=(owner,args.content_id,args.claim_id,args.executor_actor_id,args.operation_id,args.evidence_sha256)
+        if args.outcome=='publish':
+            from provider import Storage
+            reconcile_finalization(db,Storage(),*values,executor_stopped=args.executor_stopped_confirmed)
+        else:fail_finalization(db,*values,executor_stopped=args.executor_stopped_confirmed)
+    except Exception:raise SystemExit('content_recovery_failed_requires_reconciliation') from None
+    finally:
+        if db is not None:db.dispose()
+    print('content_recovery_completed')
+
+
+if __name__=='__main__':main()
diff --git a/services/content-service/repository.py b/services/content-service/repository.py
--- a/services/content-service/repository.py
+++ b/services/content-service/repository.py
@@ -0,0 +1,72 @@
+"""Short SQL transactions only; provider operations happen after these scopes exit."""
+from contextlib import contextmanager
+from uuid import uuid4
+from fastapi import HTTPException
+from sqlalchemy import text
+
+
+class Repository:
+    def __init__(self,db): self.db=db
+
+    @contextmanager
+    def scope(self,owner,caller):
+        values=owner.parameters() | {'actor':str(caller.executor_actor_id)}
+        with self.db.begin() as connection:
+            connection.execute(text("""SELECT set_config('app.content_app',:app,true),
+              set_config('app.content_kind',:kind,true),set_config('app.content_org',:org,true),
+              set_config('app.content_account',:account,true),set_config('app.org_id','',true),
+              set_config('app.actor_id',:actor,true),set_config('statement_timeout','5000',true),
+              set_config('lock_timeout','3000',true)"""),values)
+            yield connection
+
+    def event(self,c,content_id,event,operation,actor=None,account=None):
+        c.execute(text('''INSERT INTO content.owned_events(id,content_id,event_type,operation_id,initiator_actor_id,initiator_account_id)
+          VALUES(:id,:content,:event,:operation,:actor,:account)'''),
+          {'id':uuid4(),'content':str(content_id),'event':event,'operation':operation,'actor':actor,'account':account})
+
+    def observe(self,owner,caller,content_id,event,operation,actor=None,account=None):
+        with self.scope(owner,caller) as c:self.event(c,content_id,event,operation,actor,account)
+
+    def get(self,owner,caller,identity,ready=False):
+        with self.scope(owner,caller) as c:
+            row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id AND application_id=:app AND scope_kind=:kind
+              AND coalesce(org_id::text,'')=:org AND coalesce(account_id::text,'')=:account"""),owner.parameters() | {'id':str(identity)}).mappings().one_or_none()
+        if row is None:raise HTTPException(404,{'code':'content_missing'})
+        if ready and row['state']!='ready':raise HTTPException(409,{'code':'content_not_ready'})
+        return dict(row)
+
+    def create(self,body,caller,operation,actor=None,account=None):
+        owner=body.owner
+        params=owner.parameters() | {'id':str(uuid4()),'sha':body.sha256,'size':body.size,'mime':body.media_type,'actor':actor,'initiator_account':account}
+        with self.scope(owner,caller) as c:
+            c.execute(text('''INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,account_id,sha256,size,media_type,initiator_actor_id,initiator_account_id)
+              VALUES(:id,:app,:kind,NULLIF(:org,'')::uuid,NULLIF(:account,'')::uuid,:sha,:size,:mime,:actor,:initiator_account)
+              ON CONFLICT DO NOTHING'''),params)
+            row=c.execute(text("SELECT * FROM content.owned_objects WHERE sha256=:sha AND state<>'failed'"),params).mappings().one()
+            if row['size']!=body.size or row['media_type']!=body.media_type:raise HTTPException(409,{'code':'content_identity_conflict'})
+            self.event(c,row['id'],'create_resolved',operation,actor,account)
+        return dict(row)
+
+    def claim(self,owner,caller,identity,operation,actor=None,account=None):
+        with self.scope(owner,caller) as c:
+            row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id AND application_id=:app AND scope_kind=:kind
+              AND coalesce(org_id::text,'')=:org AND coalesce(account_id::text,'')=:account FOR UPDATE"""),owner.parameters() | {'id':str(identity)}).mappings().one_or_none()
+            if row is None:raise HTTPException(404,{'code':'content_missing'})
+            if row['state']=='ready':return dict(row),None
+            if row['state']!='pending':raise HTTPException(409,{'code':'finalization_requires_recovery' if row['state']=='failed' else 'finalization_in_progress'})
+            claim=uuid4()
+            c.execute(text("""UPDATE content.owned_objects SET state='finalizing',claim_id=:claim WHERE id=:id
+              AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
+              AND coalesce(account_id::text,'')=:account"""),owner.parameters() | {'claim':claim,'id':str(identity)})
+            self.event(c,identity,'finalization_claimed',operation,actor,account)
+        return dict(row),claim
+
+    def publish(self,owner,caller,identity,claim,locator,operation,actor=None,account=None):
+        with self.scope(owner,caller) as c:
+            result=c.execute(text("""UPDATE content.owned_objects SET state='ready',provider_bucket=:bucket,provider_key=:key,
+              provider_version=:version,provider_etag=:etag WHERE id=:id AND state='finalizing' AND claim_id=:claim
+              AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
+              AND coalesce(account_id::text,'')=:account RETURNING id"""),
+              owner.parameters() | {'id':str(identity),'claim':claim,'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}).scalar()
+            if result is None:raise HTTPException(409,{'code':'publication_conflict'})
+            self.event(c,identity,'finalized',operation,actor,account)
diff --git a/services/content-service/service_policy.py b/services/content-service/service_policy.py
--- a/services/content-service/service_policy.py
+++ b/services/content-service/service_policy.py
@@ -0,0 +1,70 @@
+"""Operator-owned mode0600 credential policy; no end-user authorization calls."""
+import json
+import os
+import secrets
+import stat
+from dataclasses import dataclass
+from uuid import UUID
+from fastapi import HTTPException
+
+MAX_POLICY_BYTES=1024*1024
+
+def closed_object(pairs):
+    result={}
+    for key,value in pairs:
+        if key in result:raise ValueError('service_policy_invalid')
+        result[key]=value
+    return result
+
+
+@dataclass(frozen=True)
+class Caller:
+    application_id: str
+    executor_actor_id: UUID
+    operations: frozenset
+    scope_kinds: frozenset
+
+
+class ServicePolicy:
+    def __init__(self, document):
+        if not isinstance(document,dict) or set(document) != {'version','services'} or type(document['version']) is not int or document['version'] != 1 or not isinstance(document['services'],list):
+            raise ValueError('service_policy_invalid')
+        self.entries=[]
+        for item in document['services']:
+            if not isinstance(item,dict) or set(item) != {'key','application_id','executor_actor_id','operations','scope_kinds'}:
+                raise ValueError('service_policy_invalid')
+            if (not isinstance(item['key'],str) or not item['key'] or not item['key'].isascii() or not isinstance(item['application_id'],str)
+                    or not isinstance(item['executor_actor_id'],str) or not isinstance(item['operations'],list)
+                    or not isinstance(item['scope_kinds'],list) or any(not isinstance(value,str) for value in item['operations']+item['scope_kinds'])):
+                raise ValueError('service_policy_invalid')
+            if any(secrets.compare_digest(item['key'], key) for key,_ in self.entries):
+                raise ValueError('service_policy_invalid')
+            operations=frozenset(item['operations']); kinds=frozenset(item['scope_kinds'])
+            if not operations or not operations <= {'create','finalize','metadata','read'} or not kinds or not kinds <= {'application','organization','account'}:
+                raise ValueError('service_policy_invalid')
+            from contracts import Owner
+            Owner(application_id=item['application_id'], kind='application')
+            self.entries.append((item['key'],Caller(item['application_id'],UUID(item['executor_actor_id']),operations,kinds)))
+
+    @classmethod
+    def load(cls, path):
+        fd=os.open(path,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
+        try:
+            info=os.fstat(fd)
+            if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o600 or info.st_uid != os.geteuid():
+                raise ValueError('service_policy_permissions_invalid')
+            try:
+                with os.fdopen(fd,'rb',closefd=False) as source:raw=source.read(MAX_POLICY_BYTES+1)
+                if len(raw)>MAX_POLICY_BYTES:raise ValueError('service_policy_invalid')
+                return cls(json.loads(raw.decode('utf-8'),object_pairs_hook=closed_object))
+            except Exception:raise ValueError('service_policy_invalid') from None
+        finally: os.close(fd)
+
+    def authorize(self,key,operation,owner):
+        if not isinstance(key,str) or not key.isascii():raise HTTPException(403,{'code':'content_denied'})
+        for expected,caller in self.entries:
+            if secrets.compare_digest(key,expected):
+                if operation in caller.operations and owner.application_id==caller.application_id and owner.kind in caller.scope_kinds:
+                    return caller
+                break
+        raise HTTPException(403,{'code':'content_denied'})
diff --git a/services/content-service/streaming.py b/services/content-service/streaming.py
--- a/services/content-service/streaming.py
+++ b/services/content-service/streaming.py
@@ -0,0 +1,193 @@
+"""Authorized fixed-byte transport. No database transaction is held by this module."""
+import asyncio
+from datetime import datetime,timezone
+import hashlib
+import inspect
+import re
+from threading import Lock
+import time
+from urllib.parse import quote
+from uuid import uuid4
+from fastapi.responses import JSONResponse,Response,StreamingResponse
+from diagnostics import emit
+
+BUFFER=1024*1024
+TOTAL_SECONDS=900
+AUDIT_SECONDS=2
+
+class RangeFailure(ValueError):
+    def __init__(self,status,code):self.status=status;self.code=code
+
+class TransferFailure(RuntimeError):pass
+
+def byte_range(value,size):
+    if not isinstance(value,str) or len(value)>200:raise RangeFailure(400,'invalid_range')
+    if ',' in value:raise RangeFailure(400,'unsupported_range')
+    match=re.fullmatch(r'bytes=([0-9]{0,19})-([0-9]{0,19})',value)
+    if not match or not any(match.groups()):raise RangeFailure(400,'invalid_range')
+    left,right=match.groups()
+    if not left:
+        length=int(right)
+        if length<=0:raise RangeFailure(400,'invalid_range')
+        return max(0,size-length),size-1
+    start=int(left);end=int(right) if right else size-1
+    if right and end<start:raise RangeFailure(400,'invalid_range')
+    if start>=size:raise RangeFailure(416,'range_not_satisfiable')
+    return start,min(end,size-1)
+
+class Capacity:
+    def __init__(self,total=16,per_account=2):
+        self.total=total;self.per_account=per_account;self.active=0;self.accounts={};self.lock=Lock()
+    def acquire(self,account):
+        account=str(account) if account is not None else None
+        with self.lock:
+            if self.active>=self.total or (account is not None and self.accounts.get(account,0)>=self.per_account):return None
+            self.active+=1
+            if account is not None:self.accounts[account]=self.accounts.get(account,0)+1
+        released=False
+        def release():
+            nonlocal released
+            with self.lock:
+                if released:return
+                released=True;self.active-=1
+                if account is not None:
+                    self.accounts[account]-=1
+                    if not self.accounts[account]:del self.accounts[account]
+        return release
+
+CAPACITY=Capacity()
+
+def error(status,code,headers=None):
+    return JSONResponse({'error_id':'content.'+code,'error':'Request could not be completed','details':{}},status_code=status,headers={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff',**(headers or {})})
+
+def representation(row):return '"'+hashlib.sha256((str(row['id'])+':'+row['sha256']).encode()).hexdigest()+'"'
+
+def safe_headers(row,presentation,filename):
+    mime=row['media_type'];allowed={'application/pdf','image/jpeg','image/png','text/plain','application/xml','text/html','application/json','application/octet-stream'}
+    if mime not in allowed:mime='application/octet-stream'
+    disposition='inline' if presentation=='inline' and mime=='application/pdf' else 'attachment'
+    name=filename if isinstance(filename,str) and filename else str(row['id'])+('.pdf' if mime=='application/pdf' else '.bin')
+    name=''.join(c for c in name if c not in '\r\n\x00' and ord(c)>=32).replace('/','_').replace('\\','_')[:180] or 'download'
+    ascii_name=re.sub(r'[^a-zA-Z0-9._ -]','_',name).strip(' .') or 'download'
+    return {'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Accept-Ranges':'bytes',
+            'Content-Type':mime,'Content-Disposition':disposition+'; filename="'+ascii_name+'"; filename*=UTF-8\'\''+quote(name,safe=''),
+            'ETag':representation(row),'X-Content-ID':str(row['id'])}
+
+async def observe(audit,name):
+    if audit is None:return
+    result=audit(name)
+    if inspect.isawaitable(result):await asyncio.wait_for(result,AUDIT_SECONDS)
+
+class ManagedStream(StreamingResponse):
+    def __init__(self,iterator,cleanup,**kwargs):super().__init__(iterator,**kwargs);self.cleanup=cleanup
+    async def __call__(self,scope,receive,send):
+        completed=False;cancelled=False
+        async def observed_send(message):
+            nonlocal completed,cancelled
+            try:await send(message)
+            except (asyncio.CancelledError,OSError):
+                cancelled=True
+                raise
+            if message['type']=='http.response.body' and not message.get('more_body',False):completed=True
+        try:
+            await super().__call__(scope,receive,observed_send)
+        finally:
+            try:await self.body_iterator.aclose()
+            finally:await self.cleanup(completed,cancelled)
+
+async def prepare(request,row,storage,caller_account=None,presentation='attachment',filename=None,audit=None,operation_id=None):
+    """Called only after exact service/owner/readiness authorization has finished."""
+    operation_id=operation_id or uuid4();started=time.monotonic()
+    def diagnostic(action,category,outcome):
+        emit(action,category,outcome,operation_id,content_id=row['id'],duration_ms=(time.monotonic()-started)*1000)
+    async def record(name):
+        try:await observe(audit,name)
+        except Exception:
+            diagnostic('audit','audit_unavailable','failed')
+            raise
+    headers=safe_headers(row,presentation,filename);size=int(row['size']);status=200;interval=None
+    if any(name in request.headers for name in ('if-match','if-none-match','if-modified-since','if-unmodified-since')):
+        return error(400,'unsupported_condition')
+    if request.method=='GET' and request.headers.get('range'):
+        # Without a strong matching If-Range, a complete fixed representation is safe.
+        condition=request.headers.get('if-range')
+        if condition is None or condition==headers['ETag']:
+            try:interval=byte_range(request.headers['range'],size)
+            except RangeFailure as failure:
+                return error(failure.status,failure.code,{'Content-Range':'bytes */'+str(size)} if failure.status==416 else None)
+            status=206
+    start,end=interval if interval else (0,size-1);length=end-start+1
+    headers['Content-Length']=str(length)
+    if interval:headers['Content-Range']=f'bytes {start}-{end}/{size}'
+    release=CAPACITY.acquire(caller_account)
+    if release is None:return error(429,'capacity_exceeded',{'Retry-After':'1'})
+    upstream=None;context=None;entered=False;closed=False;verified=False;deadline=time.monotonic()+TOTAL_SECONDS
+    async def cleanup(completed=False,cancelled=False):
+        nonlocal closed
+        if closed:return
+        closed=True
+        try:
+            if entered:
+                try:
+                    async with asyncio.timeout(5):await context.__aexit__(None,None,None)
+                except Exception:diagnostic('teardown','provider_unavailable','failed')
+        finally:
+            release()
+        diagnostic('transfer','cancelled' if cancelled else 'none' if completed and verified else 'incomplete',
+                   'cancelled' if cancelled else 'completed' if completed and verified else 'failed')
+        try:await record('read_completed' if completed and verified else 'read_failed')
+        except Exception:pass # diagnostic failure must not append JSON to binary output
+    try:
+        await record('read_requested')
+        if request.method=='HEAD':
+            # Authorized persisted fixed identity is sufficient; no provider body needed.
+            verified=True;await record('read_started');await cleanup(True)
+            return Response(status_code=200,headers={**headers,'Content-Length':str(size)})
+        locator={'bucket':row['provider_bucket'],'key':row['provider_key'],'version_id':row['provider_version'],'etag':row['provider_etag']}
+        diagnostic('provider_preflight','none','started')
+        context=storage.open_fixed_async(locator,start if interval else None,end if interval else None)
+        async with asyncio.timeout(min(30,max(.001,deadline-time.monotonic()))):
+            upstream=await context.__aenter__()
+            entered=True
+            wanted=206 if interval else 200
+            if upstream.status_code!=wanted:raise TransferFailure('content_provider_status')
+            if upstream.headers.get('content-length')!=str(length):raise TransferFailure('content_provider_length')
+            if upstream.headers.get('etag')!=row['provider_etag']:raise TransferFailure('content_provider_identity')
+            if row['provider_version'] and upstream.headers.get('x-amz-version-id')!=row['provider_version']:raise TransferFailure('content_provider_identity')
+            if interval and upstream.headers.get('content-range')!=headers['Content-Range']:raise TransferFailure('content_provider_range')
+            iterator=upstream.aiter_raw(chunk_size=BUFFER)
+            first=await anext(iterator,b'')
+            if not first or len(first)>length:raise TransferFailure('content_provider_truncated')
+        diagnostic('provider_preflight','none','completed')
+    except (Exception,asyncio.CancelledError) as failure:
+        diagnostic('provider_preflight','cancelled' if isinstance(failure,asyncio.CancelledError) else 'provider_unavailable','cancelled' if isinstance(failure,asyncio.CancelledError) else 'failed')
+        await cleanup(False)
+        if isinstance(failure,asyncio.CancelledError):raise
+        return error(503,'provider_unavailable')
+    async def chunks():
+        nonlocal verified
+        read=0;digest=hashlib.sha256()
+        try:
+            async with asyncio.timeout(max(.001,deadline-time.monotonic())):
+                await record('read_started')
+                diagnostic('transfer','none','started')
+                chunk=first
+                while chunk:
+                    if time.monotonic()>=deadline:raise TransferFailure('content_transfer_deadline')
+                    read+=len(chunk)
+                    if read>length:raise TransferFailure('content_provider_overlong')
+                    if not interval:digest.update(chunk)
+                    following=await anext(iterator,b'')
+                    if not following:
+                        if read!=length or (not interval and digest.hexdigest()!=row['sha256']):
+                            raise TransferFailure('content_provider_identity')
+                        verified=True
+                    yield chunk
+                    chunk=following
+        except asyncio.CancelledError:
+            diagnostic('transfer','cancelled','cancelled')
+            raise
+        except Exception:
+            diagnostic('transfer','incomplete','failed')
+            raise TransferFailure('content_transfer_incomplete') from None
+    return ManagedStream(chunks(),cleanup,status_code=status,headers=headers)
diff --git a/services/content-service/tests/NATIVE-PROOFS.md b/services/content-service/tests/NATIVE-PROOFS.md
--- a/services/content-service/tests/NATIVE-PROOFS.md
+++ b/services/content-service/tests/NATIVE-PROOFS.md
@@ -0,0 +1,93 @@
+# Content native proof inputs
+
+These drivers execute only against the retained Leave acceptance run
+`88a737dd-ad7b-429a-a83c-5d103716d659`. They do not provision production, start an
+application, replace fixtures, or delete databases/volumes. Use the pinned owner
+Python3.15 environment. The operator first restores the bound Leave fixture using its
+existing `dev.py up`/foundation procedure, starts its retained isolated Storage container,
+and starts the Content API using the selected scratch database and private policy.
+KDG is not a target. Guard failures stop execution.
+
+All private JSON inputs must be regular nonlinked mode0600 files owned by the invoking
+UID. Paths below are operator-selected absolute paths; never put credentials on the
+command line. An occupied output is refused. Each output reserves a private incomplete
+result and an fsynced `.journal` before mutation. Interrupted runs retain inventories;
+reconcile those before retrying with a fresh output. No automatic rollback/cleanup is
+attempted. Retain failed attempts as well as passing results.
+
+## Database and adoption
+
+`qualify_owned.py` takes `--prepare ROLES --admin-file ADMIN --fixture NEW_FIXTURE`.
+ROLES is `{roles:{content_migrator:password,content_runtime:password,
+content_operator:password}}`; these restricted roles must already be provisioned by the
+fixture owner. ADMIN is `{admin_url:URL}` bound to PostgreSQL on127.0.0.1:55582,
+without query/fragment. The guard checks the owned Docker target before connection;
+the admin URL is checked before CREATE DATABASE. Four new `crr_88a737ddad7b_` scratch
+databases prove clean/previous/repeat migrations and transactional failure/retry. The
+result contains their exact connection selections privately. Historical fixtures stay.
+
+Run `--fixture FIXTURE --sql --evidence NEW_RESULT` for actual role/RLS/immutability
+proofs. Run `--fixture FIXTURE --adopt --storage-file STORAGE --evidence NEW_RESULT`
+for synthetic canonical-ID legacy adoption, mismatch denial and repeated execution.
+STORAGE is the retained isolated Storage preparation document with `env` containing
+S3_PROTOCOL_ACCESS_KEY_ID/S3_PROTOCOL_ACCESS_KEY_SECRET. Endpoints and bucket are fixed
+by the driver to localhost55685 and content-read-private. It never accepts an arbitrary
+provider URL. Inventory all historical text IDs before any real adoption; these proofs
+are not an application export or production adoption approval.
+
+## HTTP, races, recovery, large transfers and container
+
+`qualify_transport.py PROOF` takes these common explicit inputs:
+
+```sh
+OWNER_PYTHON -I -B services/content-service/tests/qualify_transport.py http \
+  --api http://127.0.0.1:55686 --fixture FIXTURE --auth AUTH \
+  --storage STORAGE --evidence NEW_RESULT
+```
+
+AUTH is `{key,actor,account,pid}`: the service-policy key, configured executor UUID,
+asserted verified fixture account UUID and the actual API process PID. The private
+policy must allow `pts` create/finalize/metadata/read and the three scope kinds. The API
+uses the FIXTURE native case's content_runtime URL. Byte uploads still go directly to
+the fixed isolated Storage endpoint. These are synthetic identities only.
+
+- `http`: create/upload/finalize, exact bytes and headers, seven range/If-Range cases,
+  HEAD, anonymous/non-ASCII/wrong-app/scope denials, legacy410 and staging replay.
+- `recovery`: add `--admin-file ADMIN`. Eight actual HTTP finalizers race; the driver
+  injects a narrowly named failure trigger only in the selected scratch database,
+  proves publication rollback and re-verifies the original candidate without copying.
+  It also proves a missing candidate stays finalizing until explicit migration-only
+  failure recovery, runtime denial, event-failure rollback, exact retry/evidence conflict,
+  dedup replacement and preservation of the old failed identity. Temporary trigger
+  cleanup is recorded. An interrupted trigger operation requires operator reconciliation.
+  This isolated synchronous finalizer has returned and is the sole claim executor before
+  recovery confirms it stopped; no production executor-stop claim is implied.
+- `legacy`: add `--admin-file ADMIN`. Executes the retained PtS sealing/replay and
+  atomic legacy finalization/replacement characterization against the previous-version
+  scratch case; obsolete signed-read expectations are excluded explicitly.
+- `large`: creates a unique128MiB PDF fixture, receives it at1MiB/s, verifies all bytes,
+  asserts RSS growth under64MiB, rejects excess account/global streams at2/16 and
+  verifies18 disconnects release capacity. The host PID must match Uvicorn/port55686.
+- `container`: runs the HTTP proof on55687. Add `--container NAME --image-id sha256:...`.
+  NAME must be `content-read-api-88a737ddad7b` or a suffixed name. Before requests the
+  driver checks the exact image/run label, actual UID65532, readonly root, dropped caps,
+  no-new-privileges, loopback port, readonly policy mount and absence of adoption tools.
+  Use the same container arguments with `large` on55687 to bind measured RSS and bytes
+  to that frozen image. Runtime launch uses the bound Leave Docker network, DB hostname
+  and Storage container; it must be launched separately after frozen bundle verification.
+
+Results contain safe IDs/statuses/counts and the image digest. Journals record planned
+hashes/operations, resolved content/claim IDs and temporary trigger intent. No provider
+URL, service credential, SQL URL or payload appears in public evidence or diagnostics.
+Private credentials and raw signed-upload responses are never printed.
+
+## Build and handoff limit
+
+Use `deployment/package_runtime.py` with explicit pinned Python3.15.0/uv0.13.1,
+existing qualified offline cache and a fresh output. Preserve the previous bundle;
+build from a complete verified context. Owner verification and actual frozen-image
+proof are required after runtime source changes. The shared `ci-build.py` currently
+has no owner runtime-packaging handoff on a clean checkout (also preceding Access).
+These manual native results do not claim automated production builds. A coordinated
+PTS-ADOPT release must resolve that handoff and pass its Content consumer contract
+gate before activation; no production activation is authorized by these commands.
diff --git a/services/content-service/tests/conftest.py b/services/content-service/tests/conftest.py
--- a/services/content-service/tests/conftest.py
+++ b/services/content-service/tests/conftest.py
@@ -0,0 +1,4 @@
+"""Load this standalone owner's modules when pytest runs from the workspace root."""
+from pathlib import Path
+import sys
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
diff --git a/services/content-service/tests/native_evidence.py b/services/content-service/tests/native_evidence.py
--- a/services/content-service/tests/native_evidence.py
+++ b/services/content-service/tests/native_evidence.py
@@ -0,0 +1,34 @@
+"""Durable private inventory for the Content fixture proofs, reserved before mutation."""
+import json
+import os
+from pathlib import Path
+
+
+class Evidence:
+    def __init__(self,path,inventory=None):
+        self.path=Path(path)
+        fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
+        with os.fdopen(fd,'w') as output:
+            json.dump({'complete':False,'inventory':inventory or {}},output,indent=2)
+            output.flush();os.fsync(output.fileno())
+        journal=Path(str(self.path)+'.journal')
+        self.fd=os.open(journal,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
+        # Persist file names as well as contents before any SQL/provider mutation.
+        parent=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY)
+        try:os.fsync(parent)
+        finally:os.close(parent)
+        self.record({'event':'proof_started','inventory':inventory or {}})
+
+    def record(self,value):
+        data=(json.dumps(value,sort_keys=True)+'\n').encode()
+        with os.fdopen(os.dup(self.fd),'ab',buffering=0) as output:output.write(data);os.fsync(output.fileno())
+
+    def finish(self,value):
+        self.record({'event':'proof_completed'})
+        # This descriptor is owned by this proof, never a caller's occupied output.
+        with self.path.open('w') as output:
+            json.dump({'complete':True,**value},output,indent=2);output.write('\n');output.flush();os.fsync(output.fileno())
+        self.close()
+
+    def close(self):
+        if self.fd is not None:os.close(self.fd);self.fd=None
diff --git a/services/content-service/tests/qualify_owned.py b/services/content-service/tests/qualify_owned.py
--- a/services/content-service/tests/qualify_owned.py
+++ b/services/content-service/tests/qualify_owned.py
@@ -0,0 +1,267 @@
+"""Root-inspected isolated fixture driver. Nothing runs on import.
+
+Input mode0600 JSON: {roles:{content_migrator:password,content_runtime:password,
+content_operator:password}}. Root stages only those restricted cluster roles beforehand.
+Admin input is an explicit mode0600 JSON {admin_url:URL}; never logged. All evidence is exclusive
+mode0600 files. Run --prepare for new databases, --sql for permission qualification,
+--adopt with root supplied provider env after physical legacy fixture bytes are seeded.
+"""
+import argparse,json,os,re,sys,secrets,subprocess,hashlib,stat
+from pathlib import Path
+from uuid import uuid4
+from urllib.parse import urlsplit,urlunsplit,quote
+import psycopg
+from psycopg import sql
+from sqlalchemy import create_engine,text
+ROOT=Path(__file__).resolve().parents[3]
+OWNER=ROOT/'services/content-service'
+sys.path[:0]=[str(Path(__file__).resolve().parent),str(OWNER),str(ROOT/'services/access/tests')]
+from identity_native_guard import guard
+from native_evidence import Evidence
+ACTOR=uuid4();ORG=uuid4();CONTENT=uuid4()
+
+
+def read_private(path):
+    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
+    with os.fdopen(fd) as source:
+        info=os.fstat(source.fileno())
+        if not stat.S_ISREG(info.st_mode) or info.st_mode&0o777!=0o600 or info.st_uid!=os.getuid():raise ValueError('private_input_required')
+        raw=source.read(1024*1024+1)
+        if len(raw.encode())>1024*1024:raise ValueError('private_input_too_large')
+        return json.loads(raw)
+
+
+def write_private(path,value):
+    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
+    with os.fdopen(fd,'w') as output:json.dump(value,output,indent=2);output.write('\n')
+
+
+def url_for(admin,database,role,password):
+    parts=urlsplit(admin.replace('postgresql+psycopg:','postgresql:'))
+    if parts.scheme!='postgresql' or parts.hostname!='127.0.0.1' or parts.port!=55582 or parts.query or parts.fragment:raise ValueError('native_admin_binding_invalid')
+    return urlunsplit(('postgresql',quote(role)+':'+quote(password,safe='')+'@127.0.0.1:55582','/'+database,'',''))
+
+
+def migrate(url,revision='head'):
+    env=dict(os.environ,CONTENT_MIGRATION_DATABASE_URL=url.replace('postgresql:','postgresql+psycopg:'))
+    result=subprocess.run([sys.executable,'-m','alembic','-c',str(OWNER/'alembic.ini'),'upgrade',revision],cwd=OWNER,env=env,capture_output=True)
+    return result.returncode
+
+
+def prepare(config,path,admin_file):
+    if path.exists() or path.is_symlink() or Path(str(path)+".journal").exists():raise ValueError("fixture_output_occupied")
+    guard()
+    admin=read_private(admin_file)['admin_url']
+    admin=admin.replace('postgresql+psycopg:','postgresql:')
+    # Validate the exact admin target before connecting or creating any output.
+    url_for(admin,'postgres','content_migrator','binding-check')
+    cases={}
+    evidence=Evidence(path,{'run':'88a737dd-ad7b-429a-a83c-5d103716d659'})
+    journal=evidence.record
+    try:
+        with psycopg.connect(admin,autocommit=True) as connection:
+            for role in ('content_migrator','content_runtime','content_operator'):
+                row=connection.execute('SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname=%s',(role,)).fetchone()
+                if row is None or any(row):raise ValueError('restricted_role_required')
+            for case in ('clean','previous','native','failure'):
+                guard();database='crr_88a737ddad7b_'+secrets.token_hex(4)
+                # Exact run prefix checked before any mutable operation.
+                if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_name_invalid')
+                journal({'event':'database_planned','case':case,'database':database})
+                connection.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(database)))
+                urls={role:url_for(admin,database,role,password) for role,password in config['roles'].items()}
+                admin_parts=urlsplit(admin)
+                target_admin=urlunsplit(admin_parts._replace(path='/'+database))
+                with psycopg.connect(target_admin,autocommit=True) as target:
+                    target.execute('CREATE SCHEMA content AUTHORIZATION content_migrator')
+                    target.execute('GRANT USAGE ON SCHEMA content TO content_runtime,content_operator')
+                prior=case!='clean'
+                if migrate(urls['content_migrator'],'content_0004' if prior else 'head'):raise ValueError('controlled_migration_failed')
+                if prior:
+                    with psycopg.connect(urls['content_migrator']) as owner:
+                        owner.execute("SELECT set_config('app.org_id',%s,true),set_config('app.actor_id','legacy:fixture',true)",(str(ORG),))
+                        owner.execute("INSERT INTO content.objects(org_id,id,sha256,size,media_type,state) VALUES(%s,%s,%s,8,'application/pdf','ready')",(ORG,str(CONTENT),hashlib.sha256(b'%PDF-1.7').hexdigest()))
+                        owner.execute("INSERT INTO content.events(org_id,id,content_id,operation) VALUES(%s,%s,%s,'fixture-original')",(ORG,uuid4(),str(CONTENT)))
+                    if case=='failure':
+                        # Existing conflicting table gives concrete transactional DDL failure.
+                        with psycopg.connect(target_admin,autocommit=True) as target:target.execute('CREATE TABLE content.owned_objects(fixture_conflict boolean)')
+                        if migrate(urls['content_migrator'])==0:raise ValueError('migration_failure_not_observed')
+                        with psycopg.connect(target_admin,autocommit=True) as target:
+                            version=target.execute('SELECT version_num FROM content.alembic_version').fetchone()[0]
+                            if version!='content_0004':raise ValueError('failed_migration_ledger_changed')
+                            target.execute('DROP TABLE content.owned_objects')
+                    if migrate(urls['content_migrator']):raise ValueError('controlled_upgrade_failed')
+                if migrate(urls['content_migrator']):raise ValueError('repeat_upgrade_failed')
+                journal({'event':'case_prepared','case':case,'database':database,'previous':prior})
+                cases[case]={'database':database,'urls':urls,'source_org':str(ORG),'source_content':str(CONTENT),'actor':str(ACTOR),'previous':prior}
+        evidence.finish({'cases':cases})
+    finally:evidence.close()
+
+
+def validate_case(case):
+    database=case['database']
+    if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_name_invalid')
+    if set(case['urls'])!={'content_runtime','content_migrator','content_operator'}:raise ValueError('fixture_roles_invalid')
+    for role,url in case['urls'].items():
+        parsed=urlsplit(url)
+        if parsed.scheme!='postgresql' or parsed.hostname!='127.0.0.1' or parsed.port!=55582 or parsed.path!='/'+database or parsed.username!=role or parsed.query or parsed.fragment:
+            raise ValueError('fixture_database_binding_invalid')
+
+
+def validate_fixture(fixture):
+    guard()
+    if set(fixture) not in ({'cases'},{'cases','complete'}) or fixture.get('complete',True) is not True or set(fixture['cases'])!={'clean','previous','native','failure'}:raise ValueError('fixture_binding_invalid')
+    for case in fixture['cases'].values():
+        database=case['database']
+        if not re.fullmatch('crr_88a737ddad7b_[0-9a-f]{8}',database):raise ValueError('fixture_database_invalid')
+        if set(case['urls'])!={'content_migrator','content_runtime','content_operator'}:raise ValueError('fixture_roles_invalid')
+        for role,url in case['urls'].items():
+            parsed=urlsplit(url)
+            if parsed.scheme!='postgresql' or parsed.hostname!='127.0.0.1' or parsed.port!=55582 or parsed.path!='/'+database or parsed.username!=role or parsed.query or parsed.fragment:raise ValueError('fixture_url_invalid')
+
+
+def qualify_sql(fixture):
+    validate_fixture(fixture)
+    from contracts import Owner,CreateContent
+    from service_policy import Caller
+    from repository import Repository
+    results=[]
+    for name,case in fixture['cases'].items():
+        validate_case(case)
+        db=create_engine(case['urls']['content_runtime'].replace('postgresql:','postgresql+psycopg:'),pool_size=1,max_overflow=0,hide_parameters=True)
+        repo=Repository(db);actor=uuid4();caller=Caller('pts',actor,frozenset(),frozenset())
+        app=Owner(application_id='pts',kind='application')
+        account=Owner(application_id='pts',kind='account',account_id=uuid4())
+        org=Owner(application_id='pts',kind='organization',org_id=uuid4())
+        rows=[]
+        for owner in (app,account,org):
+            row=repo.create(CreateContent(owner=owner,sha256='b'*64,size=8,media_type='application/pdf'),caller,uuid4())
+            rows.append(row)
+        assert len({row['id'] for row in rows})==3
+        for owner,row in zip((app,account,org),rows):
+            assert repo.get(owner,caller,row['id'])['id']==row['id']
+        with repo.scope(account,caller) as c:
+            assert c.execute(text('SELECT id FROM content.owned_objects WHERE id=:id'),{'id':rows[0]['id']}).all()==[]
+        with db.begin() as c:
+            assert c.execute(text('SELECT id FROM content.owned_objects')).all()==[]
+        def deny(statement,params=None,states=('42501','23503','P0001')):
+            try:
+                with repo.scope(app,caller) as c:c.execute(text(statement),params or {})
+            except Exception as error:
+                state=getattr(getattr(error,'orig',error),'sqlstate',None)
+                if state not in states:raise AssertionError('unexpected_database_denial') from None
+                return
+            raise AssertionError('restricted_write_unexpectedly_allowed')
+        deny('CREATE TABLE content.runtime_forbidden(id int)')
+        deny('SELECT * FROM content.alembic_version')
+        deny('SELECT * FROM content.legacy_adoptions')
+        deny('SELECT * FROM content.events')
+        deny('UPDATE content.owned_objects SET application_id=\'leave\' WHERE id=:id',{'id':rows[0]['id']})
+        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type) VALUES(:id,'pts','organization',:sha,8,'application/pdf')",{'id':str(uuid4()),'sha':'c'*64},states=('42501',))
+        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,sha256,size,media_type) VALUES(:id,'pts','application',:org,:sha,8,'application/pdf')",{'id':str(uuid4()),'org':uuid4(),'sha':'c'*64},states=('23514','42501'))
+        deny("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type,state,provider_bucket,provider_key,provider_etag) VALUES(:id,'pts','application',:sha,8,'application/pdf','ready','forged','forged','forged')",{'id':str(uuid4()),'sha':'c'*64},states=('P0001',))
+        deny("INSERT INTO content.owned_events(id,content_id,event_type,operation_id) VALUES(:id,:content,'read_started',:operation)",{'id':uuid4(),'content':rows[1]['id'],'operation':uuid4()},states=('42501',))
+
+        deny("INSERT INTO content.owned_events(id,content_id,event_type,operation_id) VALUES(:id,'unknown','read_started',:op)",{'id':uuid4(),'op':uuid4()})
+        # Match the raw session owner variant but violate its required organization ID;
+        # this distinguishes structural CHECK enforcement from an earlier RLS denial.
+        try:
+            with repo.scope(app,caller) as c:
+                c.execute(text("SELECT set_config('app.content_kind','organization',true)"))
+                c.execute(text("INSERT INTO content.owned_objects(id,application_id,scope_kind,sha256,size,media_type) VALUES(:id,'pts','organization',:sha,8,'application/pdf')"),{'id':str(uuid4()),'sha':'c'*64})
+        except Exception as error:
+            assert getattr(getattr(error,'orig',error),'sqlstate',None)=='23514'
+        else:raise AssertionError('invalid_owner_variant_inserted')
+        with repo.scope(app,caller) as c:
+            assert c.execute(text('SELECT count(*) FROM content.owned_objects')).scalar()==1
+        claim_row,claim=repo.claim(app,caller,rows[0]['id'],uuid4())
+        locator={'bucket':'fixture','key':str(uuid4()),'etag':'"fixture"','version_id':None}
+        repo.publish(app,caller,rows[0]['id'],claim,locator,uuid4())
+        deny("UPDATE content.owned_objects SET provider_key='replacement' WHERE id=:id",{'id':rows[0]['id']})
+        deny("UPDATE content.owned_objects SET state='pending' WHERE id=:id",{'id':rows[0]['id']})
+        migration_db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
+        from fastapi import HTTPException
+        try:Repository(migration_db).get(account,caller,rows[0]['id'])
+        except HTTPException as error:assert error.status_code==404
+        else:raise AssertionError('migration_recovery_wrong_owner_resolved')
+        migration_db.dispose()
+        if case['previous']:
+            with psycopg.connect(case['urls']['content_migrator']) as c:
+                assert c.execute('SELECT created_by FROM content.events WHERE content_id=%s',(case['source_content'],)).fetchone()[0]=='legacy:fixture'
+        results.append({'case':name,'owner_variants':3,'foreign_digest_distinct':True,'pool_reset':True,'restricted_denials':True,'immutable_publication':True,'legacy_preserved':case['previous']})
+        db.dispose()
+    return results
+
+
+def storage_environment(path):
+    env=read_private(path)['env']
+    os.environ.update(CONTENT_BUCKET='content-read-private',CONTENT_S3_ENDPOINT='http://127.0.0.1:55685/s3',CONTENT_S3_REGION='local',CONTENT_S3_ACCESS_KEY=env['S3_PROTOCOL_ACCESS_KEY_ID'],CONTENT_S3_SECRET_KEY=env['S3_PROTOCOL_ACCESS_KEY_SECRET'])
+
+
+def qualify_adoption(fixture):
+    validate_fixture(fixture)
+    from adoption import AdoptionManifest,AdoptionInventory,adopt
+    from provider import Storage
+    results=[];storage=Storage();data=b'%PDF-1.7'
+    for name in ('previous','native'):
+        case=fixture['cases'][name]
+        validate_case(case)
+        # Exact supported source path only, never a fixture-selected URL.
+        storage.client.put_object(Bucket=storage.bucket,Key=case['source_org']+'/sealed/'+case['source_content'],Body=data,ContentType='application/pdf')
+        document={'version':1,'objects':[{'source_org_id':case['source_org'],'source_content_id':case['source_content'],
+            'sha256':hashlib.sha256(data).hexdigest(),'size':len(data),'media_type':'application/pdf',
+            'owner':{'application_id':'pts','kind':'application'},'associations':['pts:document:fixture-original']}]}
+        manifest=AdoptionManifest.model_validate(document)
+        inventory=AdoptionInventory(version=1,sources=[{key:value for key,value in document['objects'][0].items() if key in ('source_org_id','source_content_id','owner','associations')}])
+        db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
+        first=adopt(db,storage,manifest,case['actor'],inventory);assert adopt(db,storage,manifest,case['actor'],inventory)==first
+        changed=json.loads(json.dumps(document));changed['objects'][0]['associations']=['pts:document:changed']
+        try:adopt(db,storage,AdoptionManifest.model_validate(changed),case['actor'],inventory)
+        except ValueError as error:assert str(error)=='adoption_association_inventory_mismatch'
+        else:raise AssertionError('changed_manifest_accepted')
+        mismatch=json.loads(json.dumps(document));mismatch['objects'][0]['sha256']='f'*64
+        try:adopt(db,storage,AdoptionManifest.model_validate(mismatch),case['actor'],inventory)
+        except ValueError as error:assert str(error)=='adoption_byte_identity_mismatch'
+        else:raise AssertionError('mismatch_adopted')
+        with psycopg.connect(case['urls']['content_migrator']) as c:
+            original=c.execute('SELECT created_by,operation FROM content.events WHERE content_id=%s',(case['source_content'],)).fetchall()
+            assert original==[('legacy:fixture','fixture-original')]
+            assert c.execute('SELECT content_id FROM content.legacy_adoptions').fetchone()[0]==case['source_content']
+        results.append({'case':name,'identity_preserved':True,'original_event_scope_actor_retained':True,'repeat_idempotent':True,'changed_manifest_denied':True,'byte_mismatch_denied':True})
+        db.dispose()
+    return results
+
+
+def main():
+    parser=argparse.ArgumentParser();parser.add_argument('--prepare');parser.add_argument('--admin-file');parser.add_argument('--fixture',required=True);parser.add_argument('--evidence');parser.add_argument('--sql',action='store_true');parser.add_argument('--adopt',action='store_true');parser.add_argument('--storage-file')
+    args=parser.parse_args()
+    try:
+        if args.evidence and (Path(args.evidence).exists() or Path(args.evidence).is_symlink()):raise ValueError("evidence_output_occupied")
+        if args.prepare:
+            if not args.admin_file:raise ValueError('explicit_admin_input_required')
+            prepare(read_private(args.prepare),Path(args.fixture),args.admin_file)
+        if args.adopt and args.sql:raise ValueError('one_proof_per_output')
+        if args.adopt:
+            if not args.storage_file:raise ValueError('bound_storage_input_required')
+            storage_environment(args.storage_file)
+            if not args.evidence:raise ValueError('exclusive_evidence_required')
+            fixture=read_private(args.fixture);validate_fixture(fixture)
+            evidence=Evidence(args.evidence,{'databases':[case['database'] for case in fixture['cases'].values()]})
+            try:evidence.finish({'qualification':qualify_adoption(fixture)})
+            finally:evidence.close()
+        if args.sql:
+            if not args.evidence:raise ValueError('exclusive_evidence_required')
+            fixture=read_private(args.fixture);validate_fixture(fixture)
+            evidence=Evidence(args.evidence,{'databases':[case['database'] for case in fixture['cases'].values()]})
+            try:evidence.finish({'qualification':qualify_sql(fixture)})
+            finally:evidence.close()
+    except Exception as failure:
+        import traceback
+        frames=traceback.extract_tb(failure.__traceback__)
+        local=[frame.lineno for frame in frames if frame.filename==__file__]
+        print(json.dumps({'code':'content_fixture_failed','line':local[-1] if local else None}))
+        raise SystemExit('content_fixture_failed_requires_reconciliation') from None
+    print('content_fixture_completed')
+
+
+if __name__=='__main__':main()
diff --git a/services/content-service/tests/qualify_transport.py b/services/content-service/tests/qualify_transport.py
--- a/services/content-service/tests/qualify_transport.py
+++ b/services/content-service/tests/qualify_transport.py
@@ -0,0 +1,318 @@
+"""Actual HTTP/race/large/frozen-container proof on the guarded Leave fixture only.
+
+Inputs are private JSON files. No service starts or arbitrary URLs. The operator owns
+fixture/API/container setup; every proof reserves durable evidence before mutations.
+"""
+import argparse
+import concurrent.futures
+import hashlib
+import json
+import os
+from pathlib import Path
+import re
+import subprocess
+import sys
+import threading
+import time
+from uuid import UUID,uuid4
+from urllib.parse import urlsplit,urlunsplit
+import httpx
+import psycopg
+from sqlalchemy import create_engine
+ROOT=Path(__file__).resolve().parents[3]
+sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'services/content-service'),str(ROOT/'services/access/tests')]
+from identity_native_guard import guard,RUN
+from qualify_owned import read_private,validate_case,validate_fixture,url_for
+from native_evidence import Evidence
+
+
+def binding(args):
+    guard()
+    if args.api not in ('http://127.0.0.1:55686','http://127.0.0.1:55687'):
+        raise ValueError('transport_api_binding_invalid')
+    fixture=read_private(args.fixture);validate_fixture(fixture)
+    case=fixture['cases']['native'];validate_case(case)
+    auth=read_private(args.auth)
+    for field in ('actor','account'):UUID(auth[field])
+    if not isinstance(auth['key'],str) or not auth['key'].isascii() or not auth['key']:raise ValueError('transport_auth_invalid')
+    storage=read_private(args.storage)
+    env=storage['env']
+    # Endpoint never comes from the private document or caller's environment.
+    os.environ.update(CONTENT_BUCKET='content-read-private',CONTENT_S3_ENDPOINT='http://127.0.0.1:55685/s3',CONTENT_S3_REGION='local',
+                      CONTENT_S3_ACCESS_KEY=env['S3_PROTOCOL_ACCESS_KEY_ID'],CONTENT_S3_SECRET_KEY=env['S3_PROTOCOL_ACCESS_KEY_SECRET'])
+    headers={'X-Service-Key':auth['key'],'X-Initiator-Actor-Id':auth['actor'],'X-Initiator-Account-Id':auth['account'],'X-Operation-Id':str(uuid4())}
+    return case,auth,headers
+
+
+def frozen_container(name,image):
+    if not re.fullmatch(r'content-read-api-88a737ddad7b(?:-[a-z0-9-]{1,32})?',name or '') or not re.fullmatch(r'sha256:[0-9a-f]{64}',image or ''):
+        raise ValueError('transport_container_binding_invalid')
+    info=json.loads(subprocess.check_output(['docker','inspect',name],stderr=subprocess.DEVNULL))[0]
+    host=info['HostConfig']
+    if (info['Image']!=image or info['State']['Running'] is not True or info['Config']['User']!='65532:65532'
+        or info['Config']['Labels'].get('agri.leave.run')!=RUN or host['ReadonlyRootfs'] is not True
+        or 'ALL' not in host['CapDrop'] or 'no-new-privileges:true' not in host['SecurityOpt']
+        or info['NetworkSettings']['Ports'].get('8000/tcp')!=[{'HostIp':'127.0.0.1','HostPort':'55687'}]):
+        raise ValueError('transport_container_binding_invalid')
+    mount=[m for m in info['Mounts'] if m['Destination']=='/run/secrets/content-service-policy.json']
+    if len(mount)!=1 or mount[0]['RW']:raise ValueError('transport_policy_mount_invalid')
+    result=subprocess.run(['docker','exec',name,'python','-c',
+      "import os;from pathlib import Path;from service_policy import ServicePolicy;assert os.geteuid()==65532;ServicePolicy.load('/run/secrets/content-service-policy.json');assert not Path('/srv/adoption.py').exists()"],capture_output=True,timeout=10)
+    if result.returncode:raise ValueError('transport_frozen_runtime_invalid')
+    return info
+
+
+def upload_target(value):
+    parts=urlsplit(value)
+    if parts.scheme!='http' or parts.username or parts.password or parts.fragment:
+        raise ValueError('transport_upload_binding_invalid')
+    if parts.hostname=='127.0.0.1' and parts.port==55685:return value,{}
+    if parts.hostname=='content-storage-88a737ddad7b' and parts.port==5000:
+        # The same guarded provider, reached through its loopback publication. Preserve
+        # the signed authority exactly; production URLs are never rewritten this way.
+        return urlunsplit(parts._replace(netloc='127.0.0.1:55685')),{'Host':'content-storage-88a737ddad7b:5000'}
+    raise ValueError('transport_upload_binding_invalid')
+
+
+def create(client,base,headers,owner,data,evidence):
+    digest=hashlib.sha256(data).hexdigest()
+    evidence.record({'event':'object_planned','sha256':digest,'size':len(data),'operation_id':headers['X-Operation-Id']})
+    r=client.post(base+'/v2/objects',headers=headers,json={'owner':owner,'sha256':digest,'size':len(data),'media_type':'application/pdf'})
+    assert r.status_code==200,('create',r.status_code)
+    item=r.json();UUID(item['id'])
+    evidence.record({'event':'object_resolved','id':item['id'],'state':item['state']})
+    if item['state']=='pending':
+        # Upload URL is received from the approved local API; still bind its byte target.
+        target,host=upload_target(item['url'])
+        assert client.put(target,content=data,headers={'Content-Type':'application/pdf',**host}).status_code==200
+    return item,base+'/v2/objects/'+item['id']
+
+
+def http_proof(client,args,headers,ev):
+    owner={'application_id':'pts','kind':'application'};data=b'%PDF-1.7\n'+str(uuid4()).encode()
+    item,path=create(client,args.api,headers,owner,data,ev)
+    assert client.get(path+'/bytes',params=owner,headers=headers).status_code==409
+    assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
+    r=client.get(path+'/bytes',params=owner,headers=headers)
+    assert r.status_code==200 and r.content==data and r.headers['cache-control']=='private, no-store'
+    assert 'location' not in r.headers
+    cases=[('bytes=0-4',None,206,data[:5],'bytes 0-4/'+str(len(data))),('bytes=5-',None,206,data[5:],'bytes 5-'+str(len(data)-1)+'/'+str(len(data))),
+      ('bytes=-3',None,206,data[-3:],'bytes '+str(len(data)-3)+'-'+str(len(data)-1)+'/'+str(len(data))),
+      ('bytes=999-',None,416,None,'bytes */'+str(len(data))),('bytes=0-1,3-4',None,400,None,None),
+      ('bytes=0-4','"wrong"',200,data,None),('bytes=0-4',r.headers['etag'],206,data[:5],'bytes 0-4/'+str(len(data)))]
+    for value,condition,status,expected,content_range in cases:
+        selected=dict(headers,Range=value)
+        if condition:selected['If-Range']=condition
+        response=client.get(path+'/bytes',params=owner,headers=selected);assert response.status_code==status
+        assert response.headers.get('content-range')==content_range
+        if expected is not None:assert response.content==expected and int(response.headers['content-length'])==len(expected)
+    head=client.head(path+'/bytes',params=owner,headers=dict(headers,Range='bytes=0-4'))
+    assert head.status_code==200 and not head.content and int(head.headers['content-length'])==len(data)
+    for selected,status in [({},403),({**{k.encode():v.encode() for k,v in headers.items()},b'X-Service-Key':b'\xe9'},403)]:
+        assert client.get(path+'/bytes',params=owner,headers=selected).status_code==status
+    assert client.get(path+'/bytes',params=dict(owner,application_id='leave'),headers=headers).status_code==403
+    assert client.get(path+'/bytes',params={'application_id':'pts','kind':'account','account_id':str(uuid4())},headers=headers).status_code==404
+    assert client.post(args.api+'/v1/objects/'+item['id']+'/read',headers={'X-Org-Id':str(uuid4())}).status_code==410
+    target,host=upload_target(item['url'])
+    assert client.put(target,content=b'changed',headers={'Content-Type':'application/pdf',**host}).status_code==200
+    assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
+    assert client.get(path+'/bytes',params=owner,headers=headers).content==data
+    return {'http_ranges':len(cases),'head':True,'owner_denials':True,'staging_replay_fixed':True,'content_id':item['id']}
+
+
+def recovery_proof(client,args,case,auth,headers,ev):
+    from contracts import Owner
+    from adoption import reconcile_finalization
+    from provider import Storage
+    owner={'application_id':'pts','kind':'application'}
+    admin=read_private(args.admin_file)['admin_url'].replace('postgresql+psycopg:','postgresql:')
+    url_for(admin,'postgres','content_migrator','binding-check')
+    admin=urlunsplit(urlsplit(admin)._replace(path='/'+case['database']))
+    data=b'%PDF-1.7\n'+str(uuid4()).encode();item,path=create(client,args.api,headers,owner,data,ev)
+    barrier=threading.Barrier(8)
+    def finalize(_):
+        barrier.wait();return httpx.post(path+'/finalize',headers=dict(headers,**{'X-Operation-Id':str(uuid4())}),json={'owner':owner},timeout=30,trust_env=False).status_code
+    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:statuses=list(pool.map(finalize,range(8)))
+    assert 200 in statuses and set(statuses)<={200,409}
+    with psycopg.connect(admin) as db:assert db.execute("SELECT count(*) FROM content.owned_events WHERE content_id=%s AND event_type='finalized'",(item['id'],)).fetchone()[0]==1
+    other=b'%PDF-1.7\n'+str(uuid4()).encode();item,path=create(client,args.api,headers,owner,other,ev)
+    ev.record({'event':'failure_trigger_planned','database':case['database'],'trigger':'fixture_publication_failure'})
+    with psycopg.connect(admin) as db:
+        db.execute("CREATE FUNCTION content.fixture_publication_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.event_type='finalized' THEN RAISE EXCEPTION 'fixture_publication_failure'; END IF;RETURN NEW;END $$")
+        db.execute('CREATE TRIGGER fixture_publication_failure BEFORE INSERT ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.fixture_publication_failure()')
+    try:assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==503
+    finally:
+        with psycopg.connect(admin) as db:db.execute('DROP TRIGGER fixture_publication_failure ON content.owned_events');db.execute('DROP FUNCTION content.fixture_publication_failure()')
+        ev.record({'event':'failure_trigger_removed'})
+    with psycopg.connect(admin) as db:
+        row=db.execute('SELECT state,claim_id,provider_key FROM content.owned_objects WHERE id=%s',(item['id'],)).fetchone();assert row[0]=='finalizing' and row[2] is None
+        assert db.execute("SELECT count(*) FROM content.owned_events WHERE content_id=%s AND event_type='finalized'",(item['id'],)).fetchone()[0]==0
+    # HTTP finalizer returned; this isolated API is the sole executor and cannot retake a claim.
+    storage=Storage()
+    def never_copy(*a,**k):raise AssertionError('recovery_recopied_candidate')
+    storage.client.copy_object=never_copy
+    db=create_engine(case['urls']['content_migrator'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
+    recovery_operation=uuid4();recovery_evidence=hashlib.sha256(json.dumps({'id':item['id'],'claim':str(row[1]),'candidate':'retained'},sort_keys=True).encode()).hexdigest()
+    ev.record({'event':'publication_recovery_planned','id':item['id'],'claim':str(row[1]),'operation_id':str(recovery_operation),'evidence_sha256':recovery_evidence})
+    ready=reconcile_finalization(db,storage,Owner(**owner),item['id'],row[1],auth['actor'],recovery_operation,recovery_evidence,executor_stopped=True)
+    assert ready['state']=='ready' and client.get(path+'/bytes',headers=headers,params=owner).content==other
+    ev.record({'event':'selected_candidate_delete_planned','content_id':item['id'],'claim_id':str(row[1])})
+    storage.client.delete_object(Bucket=storage.bucket,Key=ready['provider_key'])
+    denied=client.get(path+'/bytes',headers=headers,params=owner)
+    assert denied.status_code==503 and denied.json()['error_id']=='content.provider_unavailable'
+    terminal=terminal_proof(client,args,case,auth,headers,ev,admin,db)
+    db.dispose()
+    return {'terminal_recovery':terminal,'race_statuses':statuses,'one_finalized_event':True,'publication_rollback':True,'same_candidate_no_copy':True,'missing_provider_503':True}
+
+
+def terminal_proof(client,args,case,auth,headers,ev,admin,migration_db):
+    from contracts import Owner,CreateContent
+    from repository import Repository
+    from service_policy import Caller
+    from adoption import fail_finalization,reconcile_finalization
+    from provider import Storage
+    owner=Owner(application_id='pts',kind='application');caller=Caller('pts',UUID(auth['actor']),frozenset(),frozenset())
+    runtime_db=create_engine(case['urls']['content_runtime'].replace('postgresql:','postgresql+psycopg:'),hide_parameters=True)
+    repo=Repository(runtime_db);data=b'%PDF-1.7\n'+str(uuid4()).encode()
+    body=CreateContent(owner=owner,sha256=hashlib.sha256(data).hexdigest(),size=len(data),media_type='application/pdf')
+    row=repo.create(body,caller,uuid4());identity=row['id'];_,claim=repo.claim(owner,caller,identity,uuid4());operation=uuid4()
+    digest=hashlib.sha256(json.dumps({'id':identity,'claim':str(claim),'observation':'no candidate; sole claim call returned'},sort_keys=True).encode()).hexdigest()
+    ev.record({'event':'terminal_recovery_planned','id':identity,'claim':str(claim),'operation_id':str(operation),'evidence_sha256':digest})
+    values=(owner,identity,claim,auth['actor'],operation,digest)
+    try:fail_finalization(migration_db,*values)
+    except ValueError:pass
+    else:raise AssertionError('stopped_confirmation_not_required')
+    try:fail_finalization(runtime_db,*values,executor_stopped=True)
+    except ValueError:pass
+    else:raise AssertionError('runtime_terminal_recovery_permitted')
+    try:reconcile_finalization(migration_db,Storage(),*values,executor_stopped=True)
+    except Exception:pass
+    else:raise AssertionError('missing_candidate_published')
+    assert repo.get(owner,caller,identity)['state']=='finalizing'
+    ev.record({'event':'terminal_event_failure_trigger_planned','trigger':'fixture_recovery_failure'})
+    with psycopg.connect(admin) as db:
+        db.execute("CREATE FUNCTION content.fixture_recovery_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.event_type LIKE 'finalization_recovery_failed:%' THEN RAISE EXCEPTION 'fixture_recovery_failure'; END IF;RETURN NEW;END $$")
+        db.execute('CREATE TRIGGER fixture_recovery_failure BEFORE INSERT ON content.owned_events FOR EACH ROW EXECUTE FUNCTION content.fixture_recovery_failure()')
+    try:
+        try:fail_finalization(migration_db,*values,executor_stopped=True)
+        except Exception:pass
+        else:raise AssertionError('event_failure_ignored')
+        assert repo.get(owner,caller,identity)['state']=='finalizing'
+        with psycopg.connect(admin) as db:assert db.execute('SELECT count(*) FROM content.owned_events WHERE operation_id=%s',(operation,)).fetchone()[0]==0
+    finally:
+        with psycopg.connect(admin) as db:db.execute('DROP TRIGGER fixture_recovery_failure ON content.owned_events');db.execute('DROP FUNCTION content.fixture_recovery_failure()')
+        ev.record({'event':'terminal_event_failure_trigger_removed'})
+    assert fail_finalization(migration_db,*values,executor_stopped=True)['state']=='failed'
+    assert fail_finalization(migration_db,*values,executor_stopped=True)['state']=='failed'
+    try:fail_finalization(migration_db,owner,identity,claim,auth['actor'],operation,'f'*64,executor_stopped=True)
+    except ValueError:pass
+    else:raise AssertionError('changed_evidence_accepted')
+    with psycopg.connect(admin) as db:
+        result=db.execute('SELECT claim_id,state FROM content.owned_objects WHERE id=%s',(identity,)).fetchone();assert result==(claim,'failed')
+        result=db.execute('SELECT event_type,executor_actor_id FROM content.owned_events WHERE operation_id=%s',(operation,)).fetchall();assert result==[('finalization_recovery_failed:sha256:'+digest,UUID(auth['actor']))]
+    replacement=repo.create(body,caller,uuid4());assert replacement['id']!=identity
+    try:repo.publish(owner,caller,identity,claim,{'bucket':'fixture','key':'unused','etag':'"unused"'},uuid4())
+    except Exception:pass
+    else:raise AssertionError('failed_identity_published')
+    assert repo.get(owner,caller,identity)['state']=='failed'
+    runtime_db.dispose()
+    return {'runtime_denied':True,'missing_candidate_not_published':True,'event_failure_rollback':True,'exact_retry_resolved':True,'evidence_conflict_denied':True,'dedup_replacement':True,'old_identity_retained':True}
+
+
+def legacy_proof(args,fixture,ev):
+    import importlib.util
+    import pytest
+    case=fixture['cases']['previous'];validate_case(case)
+    admin=read_private(args.admin_file)['admin_url'].replace('postgresql+psycopg:','postgresql:')
+    url_for(admin,'postgres','content_migrator','binding-check')
+    admin=urlunsplit(urlsplit(admin)._replace(path='/'+case['database']))
+    ev.record({'event':'legacy_characterization_planned','database':case['database']})
+    sys.path.insert(0,str(ROOT))
+    spec=importlib.util.spec_from_file_location('retained_legacy_content_tests',ROOT/'apps/pts/tests/test_services.py')
+    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    def engine(url):
+        role=urlsplit(url).username
+        selected=admin if role=='postgres' else case['urls'][role].replace('postgresql:','postgresql+psycopg:')
+        return create_engine(selected,hide_parameters=True)
+    module.engine=engine
+    with pytest.MonkeyPatch.context() as patch:
+        patch.setenv('PTS_TEST_DATABASE_URL','postgresql+psycopg://postgres:pts-disposable@127.0.0.1:55582/'+case['database'])
+        module.test_s3_sealed_identity_ignores_replayed_staging()
+        module.test_finalized_audit_is_atomic_and_failed_identity_can_be_replaced(patch)
+    return {'passed':2,'legacy_sealing_and_atomic_finalization':True}
+
+
+def rss(pid):
+    for line in Path('/proc/'+str(pid)+'/status').read_text().splitlines():
+        if line.startswith('VmRSS:'):return int(line.split()[1])*1024
+    raise ValueError('transport_rss_unavailable')
+
+
+def large_proof(client,args,headers,pid,ev):
+    owner={'application_id':'pts','kind':'application'};size=128*1024*1024
+    # Unique content per execution; retained failed runs never poison a later proof.
+    prefix=b'%PDF-1.7\n'+str(uuid4()).encode();chunk=prefix+b'x'*(1024*1024-len(prefix));digest=hashlib.sha256()
+    for _ in range(128):digest.update(chunk)
+    ev.record({'event':'large_object_planned','sha256':digest.hexdigest(),'size':size})
+    r=client.post(args.api+'/v2/objects',headers=headers,json={'owner':owner,'sha256':digest.hexdigest(),'size':size,'media_type':'application/pdf'});assert r.status_code==200
+    item=r.json();UUID(item['id']);ev.record({'event':'object_resolved','id':item['id']})
+    target,host=upload_target(item['url'])
+    assert client.put(target,content=(chunk for _ in range(128)),headers={'Content-Type':'application/pdf','Content-Length':str(size),**host}).status_code==200
+    path=args.api+'/v2/objects/'+item['id'];assert client.post(path+'/finalize',headers=headers,json={'owner':owner}).status_code==200
+    before=rss(pid);peak=before;total=0;actual=hashlib.sha256();start=time.monotonic()
+    with client.stream('GET',path+'/bytes',headers=headers,params=owner) as stream:
+        assert stream.status_code==200
+        for block in stream.iter_bytes(1024*1024):
+            total+=len(block);actual.update(block);peak=max(peak,rss(pid));time.sleep(1)
+    elapsed=time.monotonic()-start
+    assert total==size and actual.hexdigest()==digest.hexdigest() and elapsed>=120
+    assert peak-before<64*1024*1024
+    for count in (2,16):
+        contexts=[]
+        try:
+            for _ in range(count):
+                selected=headers if count==2 else dict(headers,**{'X-Initiator-Account-Id':str(uuid4())})
+                context=client.stream('GET',path+'/bytes',headers=selected,params=owner);response=context.__enter__();contexts.append(context);assert response.status_code==200
+            selected=headers if count==2 else dict(headers,**{'X-Initiator-Account-Id':str(uuid4())})
+            assert client.get(path+'/bytes',headers=selected,params=owner).status_code==429
+        finally:
+            for context in contexts:context.__exit__(None,None,None)
+        time.sleep(3)
+        assert client.head(path+'/bytes',headers=headers,params=owner).status_code==200
+    return {'bytes':total,'seconds':round(elapsed,3),'rss_before':before,'rss_peak':peak,'rss_growth':peak-before,'sha256_verified':True,'cancelled_streams':18,'capacity_recovered':True,'content_id':item['id']}
+
+
+def main():
+    p=argparse.ArgumentParser(description=__doc__)
+    p.add_argument('proof',choices=['http','recovery','large','container','legacy'])
+    for name in ('api','fixture','auth','storage','evidence'):p.add_argument('--'+name,required=True)
+    p.add_argument('--admin-file');p.add_argument('--container');p.add_argument('--image-id');args=p.parse_args()
+    try:
+        case,auth,headers=binding(args);info=None
+        if args.api.endswith(':55687') or args.proof=='container':
+            if not args.api.endswith(':55687'):raise ValueError('transport_container_api_invalid')
+            info=frozen_container(args.container,args.image_id)
+        if args.proof in ('recovery','legacy') and not args.admin_file:raise ValueError('transport_admin_required')
+        pid=info['State']['Pid'] if info else auth['pid']
+        if args.proof=='large' and not info:
+            # Match the selected host process before measuring memory.
+            command=Path('/proc/'+str(pid)+'/cmdline').read_bytes()
+            if b'uvicorn' not in command or b'55686' not in command:raise ValueError('transport_pid_binding_invalid')
+        ev=Evidence(args.evidence,{'run':RUN,'database':case['database'],'api':args.api,'image_id':info['Image'] if info else None})
+        try:
+            with httpx.Client(timeout=180,trust_env=False) as client:
+                if args.proof in ('http','container'):result=http_proof(client,args,headers,ev)
+                elif args.proof=='recovery':result=recovery_proof(client,args,case,auth,headers,ev)
+                elif args.proof=='legacy':result=legacy_proof(args,read_private(args.fixture),ev)
+                else:result=large_proof(client,args,headers,pid,ev)
+            ev.finish({'proof':args.proof,'results':result,'image_id':info['Image'] if info else None})
+        finally:ev.close()
+    except Exception as failure:
+        import traceback
+        local=[frame.lineno for frame in traceback.extract_tb(failure.__traceback__) if frame.filename==__file__]
+        print(json.dumps({'code':'content_transport_failed','line':local[-1] if local else None}))
+        raise SystemExit('content_transport_failed_requires_reconciliation') from None
+    print('content_transport_qualified')
+
+
+if __name__=='__main__':main()
diff --git a/services/content-service/tests/test_adoption.py b/services/content-service/tests/test_adoption.py
--- a/services/content-service/tests/test_adoption.py
+++ b/services/content-service/tests/test_adoption.py
@@ -0,0 +1,78 @@
+import pytest
+from adoption import AdoptionManifest
+from uuid import uuid4
+
+
+def entry(identity=None):
+    return {'source_org_id':str(uuid4()),'source_content_id':identity or str(uuid4()),
+            'sha256':'a'*64,'size':8,'media_type':'application/pdf',
+            'owner':{'application_id':'pts','kind':'application'},'associations':['pts:document:fixture']}
+
+
+def test_manifest_is_closed_and_rejects_duplicate_ids():
+    first=entry()
+    assert len(AdoptionManifest(version=1,objects=[first]).objects)==1
+    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first,entry(first['source_content_id'])])
+    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first | {'source_url':'https://untrusted'}])
+
+
+def test_unknown_or_unexpected_associations_are_rejected_before_provider():
+    from adoption import AdoptionInventory,validate_inventory
+    first=entry()
+    manifest=AdoptionManifest(version=1,objects=[first])
+    known={'source_org_id':first['source_org_id'],'source_content_id':first['source_content_id'],
+           'owner':first['owner'],'associations':first['associations']}
+    inventory=AdoptionInventory(version=1,sources=[known])
+    validate_inventory(manifest,inventory)
+    unknown=entry()
+    with pytest.raises(ValueError,match='adoption_source_not_in_inventory'):
+        validate_inventory(AdoptionManifest(version=1,objects=[unknown]),inventory)
+    changed=first | {'associations':['pts:document:unexpected']}
+    with pytest.raises(ValueError,match='adoption_association_inventory_mismatch'):
+        validate_inventory(AdoptionManifest(version=1,objects=[changed]),inventory)
+
+
+def test_historical_supported_id_is_preserved_canonically_and_text_requires_resolution():
+    from adoption import AdoptionItem
+    first=entry();identity=first['source_content_id']
+    assert str(AdoptionItem.model_validate(first).source_content_id)==identity
+    with pytest.raises(ValueError):AdoptionItem.model_validate(first | {'source_content_id':'legacy-opaque-text'})
+
+
+def test_manifest_duplicate_association_and_invalid_owner_rejected():
+    first=entry()
+    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first|{'associations':['same','same']}])
+    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first|{'owner':{'application_id':'pts','kind':'account'}}])
+
+
+def test_inventory_mismatch_precedes_database_and_provider_access():
+    from adoption import AdoptionInventory,adopt
+    first=entry()
+    inventory=AdoptionInventory(version=1,sources=[{key:value for key,value in first.items() if key in ('source_org_id','source_content_id','owner','associations')}])
+    changed=first|{'owner':{'application_id':'leave','kind':'application'}}
+    class ForbiddenDatabase:
+        def begin(self):raise AssertionError('database accessed')
+    class ForbiddenProvider:
+        def seal_candidate(self,*args):raise AssertionError('provider accessed')
+    with pytest.raises(ValueError,match='adoption_owner_inventory_mismatch'):
+        adopt(ForbiddenDatabase(),ForbiddenProvider(),AdoptionManifest(version=1,objects=[changed]),uuid4(),inventory)
+
+
+@pytest.mark.parametrize('outcome',['publish','fail'])
+def test_recovery_requires_stopped_executor_and_canonical_evidence_before_access(outcome):
+    import adoption
+    from contracts import Owner
+    class NeverDatabase:
+        def begin(self):raise AssertionError('database accessed')
+    owner=Owner(application_id='pts',kind='application')
+    args=(NeverDatabase(),object(),owner,uuid4(),uuid4(),uuid4(),uuid4(),'a'*64) if outcome=='publish' else (NeverDatabase(),owner,uuid4(),uuid4(),uuid4(),uuid4(),'a'*64)
+    selected=adoption.reconcile_finalization if outcome=='publish' else adoption.fail_finalization
+    with pytest.raises(ValueError,match='recovery_stopped_executor_required'):selected(*args)
+    with pytest.raises(ValueError,match='recovery_evidence_invalid'):selected(*args[:-1],'NOT-CANONICAL',executor_stopped=True)
+
+
+def test_recovery_cli_is_closed_and_requires_exact_operator_inputs():
+    import recovery_cli
+    parser=recovery_cli.parser()
+    with pytest.raises(SystemExit):parser.parse_args(['fail'])
+    with pytest.raises(SystemExit):parser.parse_args(['--automatic'])
diff --git a/services/content-service/tests/test_client.py b/services/content-service/tests/test_client.py
--- a/services/content-service/tests/test_client.py
+++ b/services/content-service/tests/test_client.py
@@ -0,0 +1,32 @@
+import asyncio
+from pathlib import Path
+import sys
+from uuid import uuid4
+import httpx
+import pytest
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
+from client import ContentClient,ContentError
+
+
+def invoke(handler):
+    async def run():
+        client=ContentClient('http://content','secret','pts',transport=httpx.MockTransport(handler))
+        async with client.read(uuid4(),{'application_id':'pts','kind':'application'},account_id=uuid4(),actor_id=uuid4(),operation_id=uuid4()) as response:
+            return await response.aread()
+    return asyncio.run(run())
+
+
+def test_client_preserves_typed_conflicts():
+    with pytest.raises(ContentError) as error:invoke(lambda request:httpx.Response(409,json={'error_id':'content.not_ready'}))
+    assert error.value.error_id=='content.not_ready'
+
+
+def test_client_rejects_provider_redirect_without_following():
+    calls=[]
+    def handler(request):calls.append(request.url);return httpx.Response(307,headers={'location':'https://provider/secret'})
+    with pytest.raises(ContentError):invoke(handler)
+    assert len(calls)==1
+
+
+def test_client_requires_private_bound_representation():
+    with pytest.raises(ContentError):invoke(lambda request:httpx.Response(200,content=b'bytes'))
diff --git a/services/content-service/tests/test_deployment_package.py b/services/content-service/tests/test_deployment_package.py
--- a/services/content-service/tests/test_deployment_package.py
+++ b/services/content-service/tests/test_deployment_package.py
@@ -0,0 +1,78 @@
+"""Own lock/source binding, isolated image inputs and fail-closed packaging."""
+from pathlib import Path
+import importlib.util
+import json
+import os
+import pytest
+OWNER=Path(__file__).resolve().parents[1]
+
+def module():
+    path=OWNER/'deployment/package_runtime.py'
+    spec=importlib.util.spec_from_file_location('content_package',path)
+    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
+
+def binding(tmp_path,*,layout=True):
+    m=module();root=tmp_path/'binding';root.mkdir();bundle=root/'runtime-bundle';bundle.mkdir()
+    for name in m.INPUTS:
+        target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('source:'+name)
+    if layout:
+        for name in ('python/bin/python3.15','python/lib/python3.15/encodings/__init__.py','site-packages/fastapi/__init__.py','site-packages/uvicorn/__init__.py','site-packages/boto3/__init__.py','site-packages/botocore/__init__.py'):
+            p=bundle/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic layout fixture')
+        (bundle/'python/bin/python3.15').chmod(0o755)
+        code=bundle/'owner-code';code.mkdir()
+        for name in m.SOURCES:(code/name).write_bytes((root/name).read_bytes())
+    else:(bundle/'payload.txt').write_text('synthetic payload')
+    manifest={'schema_version':1,'python_version':'3.15.0','uv_version':'0.13.1','inputs':{name:m.digest(root/name) for name in m.INPUTS},'files':m.inventory(bundle)}
+    (bundle/'provenance.json').write_text(json.dumps(manifest));return m,root,bundle,manifest
+
+def test_content_image_uses_owner_frozen_bundle_and_explicit_python15():
+    source=(OWNER/'deployment/Dockerfile').read_text()
+    assert 'apps/pts/requirements.txt' not in source
+    assert 'runtime-bundle' in source and '/opt/python/bin/python3.15' in source
+    assert 'verify_runtime.py' in source
+
+def test_occupied_output_refuses_before_tool_execution(tmp_path):
+    m=module();out=tmp_path/'occupied';out.mkdir();(out/'retained').write_text('evidence')
+    with pytest.raises(ValueError):m.package(OWNER,Path('/unselected/python'),Path('/unselected/uv'),Path('/unselected/cache'),out)
+    assert (out/'retained').read_text()=='evidence'
+
+def test_bundle_verifier_rejects_stale_owner_input_and_extra_payload(tmp_path):
+    m,root,bundle,manifest=binding(tmp_path)
+    assert m.verify(root,bundle)==manifest
+    (root/'uv.lock').write_text('stale lock')
+    with pytest.raises(ValueError):m.verify(root,bundle)
+    (root/'uv.lock').write_text('source:uv.lock')
+    (bundle/'unexpected.txt').write_text('foreign payload')
+    with pytest.raises(ValueError):m.verify(root,bundle)
+
+def test_reinventoried_packaged_source_must_match_authoritative_input(tmp_path):
+    m,root,bundle,manifest=binding(tmp_path)
+    (bundle/'owner-code/main.py').write_text('different source')
+    manifest['files']=m.inventory(bundle);(bundle/'provenance.json').write_text(json.dumps(manifest))
+    with pytest.raises(ValueError):m.verify(root,bundle)
+
+def test_self_consistent_incomplete_payload_is_not_a_runtime(tmp_path):
+    m,root,bundle,_=binding(tmp_path,layout=False)
+    with pytest.raises(ValueError):m.verify(root,bundle)
+
+def test_selected_interpreter_requires_owner_execute_permission(tmp_path):
+    m,root,bundle,_=binding(tmp_path)
+    (bundle/'python/bin/python3.15').chmod(0o644)
+    with pytest.raises(ValueError):m.verify(root,bundle)
+
+def test_bundle_requires_content_transport_and_owner_runtime_modules():
+    m=module()
+    expected={'contracts.py','service_policy.py','repository.py','owned_api.py','provider.py','streaming.py','client.py'}
+    assert expected <= set(m.SOURCES)
+    context=(OWNER/'deployment/Dockerfile.dockerignore').read_text()
+    for name in expected:assert '!services/content-service/'+name in context
+    assert 'adoption.py' not in m.SOURCES
+    assert 'recover_failed.py' not in m.SOURCES
+
+
+def test_bundle_rejects_missing_provider_dependency(tmp_path):
+    m,root,bundle,manifest=binding(tmp_path)
+    (bundle/'site-packages/boto3/__init__.py').unlink()
+    manifest['files']=m.inventory(bundle)
+    (bundle/'provenance.json').write_text(json.dumps(manifest))
+    with pytest.raises(ValueError):m.verify(root,bundle)
diff --git a/services/content-service/tests/test_diagnostics.py b/services/content-service/tests/test_diagnostics.py
--- a/services/content-service/tests/test_diagnostics.py
+++ b/services/content-service/tests/test_diagnostics.py
@@ -0,0 +1,105 @@
+"""Inspect actual selected log records under critical-only application hosting."""
+import asyncio
+from contextlib import asynccontextmanager
+import hashlib
+import json
+import logging
+from uuid import uuid4
+
+import pytest
+from starlette.requests import Request
+
+SENTINEL='SENSITIVE https://private.invalid/object?credential=secret account-and-payload'
+
+
+@pytest.mark.parametrize('fault',['preflight','transfer','cancel','teardown','audit'])
+def test_selected_diagnostics_survive_critical_hosting_and_redact_sensitive_failures(fault):
+    import diagnostics,streaming
+    records=[]
+    class Captured(logging.Handler):
+        def emit(self,record):records.append(record)
+    handler=Captured();diagnostics.LOGGER.addHandler(handler)
+    root=logging.getLogger();previous=root.level;root.setLevel(logging.CRITICAL)
+    operation=uuid4();identity=uuid4()
+    class Upstream:
+        status_code=200;headers={'content-length':'6','etag':'"fixed"'}
+        async def aiter_raw(self,chunk_size):
+            yield b'ab'
+            if fault=='transfer':raise RuntimeError(SENTINEL)
+            yield b'cdef'
+    class Storage:
+        @asynccontextmanager
+        async def open_fixed_async(self,*args):
+            if fault=='preflight':raise RuntimeError(SENTINEL)
+            try:yield Upstream()
+            finally:
+                if fault=='teardown':raise RuntimeError(SENTINEL)
+    async def audit(event):
+        if fault=='audit':
+            from sqlalchemy.exc import OperationalError
+            raise OperationalError(SENTINEL,{'sensitive':SENTINEL},RuntimeError(SENTINEL))
+    async def run():
+        row=dict(id=str(identity),sha256=hashlib.sha256(b'abcdef').hexdigest(),size=6,media_type='text/plain',provider_bucket=SENTINEL,provider_key=SENTINEL,provider_version=None,provider_etag='"fixed"')
+        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit,operation_id=operation)
+        async def receive():await asyncio.Future()
+        async def send(message):
+            if fault=='cancel' and message['type']=='http.response.body':raise asyncio.CancelledError()
+        try:await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
+        except (streaming.TransferFailure,asyncio.CancelledError):pass
+    try:asyncio.run(run())
+    finally:
+        root.setLevel(previous);diagnostics.LOGGER.removeHandler(handler)
+    assert records
+    values=[json.loads(record.getMessage()) for record in records]
+    required={'service','action','error_category','outcome','duration_ms','operation_id','content_id'}
+    for record,value in zip(records,values):
+        assert set(value)==required
+        assert value['service']=='content' and value['operation_id']==str(operation) and value['content_id']==str(identity)
+        assert value['duration_ms']>=0
+        assert record.exc_info is None and record.stack_info is None
+        assert SENTINEL not in record.getMessage()
+        assert 'private.invalid' not in record.getMessage()
+    action={'preflight':'provider_preflight','transfer':'transfer','cancel':'transfer','teardown':'teardown','audit':'audit'}[fault]
+    assert any(value['action']==action and value['outcome'] in ('failed','cancelled') for value in values)
+    if fault=='cancel':assert any(value['error_category']=='cancelled' for value in values)
+    assert streaming.CAPACITY.active==0
+
+
+def test_provider_construction_logs_selected_authorized_reference(monkeypatch):
+    import main,owned_api,diagnostics
+    import httpx
+    from service_policy import ServicePolicy
+    identity=uuid4();operation=uuid4();records=[]
+    class Captured(logging.Handler):
+        def emit(self,record):records.append(json.loads(record.getMessage()))
+    class Repository:
+        def __init__(self,db):pass
+        def get(self,*args):return {'id':str(identity)}
+    async def inline(function,*args):return function(*args)
+    def fail():raise RuntimeError(SENTINEL)
+    monkeypatch.setattr(owned_api,'Repository',Repository)
+    monkeypatch.setattr(owned_api,'run_in_threadpool',inline)
+    monkeypatch.setattr(main,'Storage',fail)
+    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
+    app=main.create_app(db=object(),policy=policy)
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            response=await client.get(f'/v2/objects/{identity}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret','X-Operation-Id':str(operation)})
+            assert response.status_code==503 and SENTINEL not in response.text
+    handler=Captured();diagnostics.LOGGER.addHandler(handler)
+    try:asyncio.run(run())
+    finally:diagnostics.LOGGER.removeHandler(handler)
+    assert len(records)==1
+    assert records[0]['action']=='provider_construction'
+    assert records[0]['operation_id']==str(operation) and records[0]['content_id']==str(identity)
+    assert SENTINEL not in json.dumps(records)
+
+
+def test_diagnostics_are_frozen_runtime_inputs():
+    from pathlib import Path
+    import importlib.util
+    owner=Path(__file__).resolve().parents[1]
+    spec=importlib.util.spec_from_file_location('diagnostic_package_verifier',owner/'deployment/verify_runtime.py')
+    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    assert 'diagnostics.py' in module.SOURCES
+    assert '!services/content-service/diagnostics.py' in (owner/'deployment/Dockerfile.dockerignore').read_text()
diff --git a/services/content-service/tests/test_native_guard.py b/services/content-service/tests/test_native_guard.py
--- a/services/content-service/tests/test_native_guard.py
+++ b/services/content-service/tests/test_native_guard.py
@@ -0,0 +1,72 @@
+from pathlib import Path
+from uuid import uuid4
+import pytest
+import qualify_owned
+
+
+def fixture():
+    cases={}
+    for name in ('clean','previous','native','failure'):
+        database='crr_88a737ddad7b_12345678'
+        cases[name]={'database':database,'urls':{role:'postgresql://'+role+':fixture@127.0.0.1:55582/'+database for role in ('content_migrator','content_runtime','content_operator')}}
+    return {'cases':cases}
+
+
+def test_native_binding_requires_scratch_name_role_host_port_and_database(monkeypatch):
+    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
+    qualify_owned.validate_fixture(fixture())
+    for fault in ('database','host','port','role','query','target'):
+        doc=fixture();case=doc['cases']['native']
+        if fault=='database':case['database']='other_app'
+        else:
+            url=case['urls']['content_runtime']
+            case['urls']['content_runtime']={'host':url.replace('127.0.0.1','localhost'),'port':url.replace('55582','55482'),'role':url.replace('content_runtime:','postgres:'),'query':url+'?options=unsafe','target':url.replace('/crr_88a737ddad7b_12345678','/other_app')}[fault]
+        with pytest.raises(ValueError):qualify_owned.validate_fixture(doc)
+
+
+def test_occupied_fixture_rejected_before_native_target_or_mutation(monkeypatch,tmp_path):
+    path=tmp_path/'fixture.json';path.write_text('retained')
+    monkeypatch.setattr(qualify_owned,'guard',lambda:pytest.fail('native target touched before occupied-output rejection'))
+    with pytest.raises(ValueError):qualify_owned.prepare({},path,tmp_path/'private-admin.json')
+    assert path.read_text()=='retained'
+
+
+def test_bad_admin_binding_rejected_before_connection_or_output(monkeypatch,tmp_path):
+    import json
+    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
+    monkeypatch.setattr(qualify_owned.psycopg,'connect',lambda *a,**k:pytest.fail('connection before admin binding'))
+    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55482/postgres'}));admin.chmod(0o600)
+    output=tmp_path/'fixture.json'
+    with pytest.raises(ValueError,match='native_admin_binding_invalid'):
+        qualify_owned.prepare({'roles':{}},output,admin)
+    assert not output.exists()
+
+
+def test_uncreatable_fixture_reserved_before_connection(monkeypatch,tmp_path):
+    import json
+    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
+    monkeypatch.setattr(qualify_owned.psycopg,'connect',lambda *a,**k:pytest.fail('connection before reserving output'))
+    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55582/postgres'}));admin.chmod(0o600)
+    output=tmp_path/'absent'/'fixture.json'
+    with pytest.raises(OSError):qualify_owned.prepare({'roles':{}},output,admin)
+
+
+def test_prepare_reserves_output_and_journals_failure(monkeypatch,tmp_path):
+    import json
+    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
+    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55582/postgres'}));admin.chmod(0o600)
+    output=tmp_path/'fixture.json'
+    def fail(*args,**kwargs):
+        assert output.is_file(), 'output must be durable before mutation'
+        assert json.loads(output.read_text())['complete'] is False
+        raise RuntimeError('sensitive provider sentinel')
+    monkeypatch.setattr(qualify_owned.psycopg,'connect',fail)
+    with pytest.raises(RuntimeError):qualify_owned.prepare({'roles':{}},output,admin)
+    assert 'sensitive' not in output.read_text()
+    assert Path(str(output)+'.journal').exists()
+
+
+def test_incomplete_fixture_is_never_usable(monkeypatch):
+    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
+    qualify_owned.validate_fixture(fixture()|{'complete':True})
+    with pytest.raises(ValueError):qualify_owned.validate_fixture(fixture()|{'complete':False})
diff --git a/services/content-service/tests/test_owned_content.py b/services/content-service/tests/test_owned_content.py
--- a/services/content-service/tests/test_owned_content.py
+++ b/services/content-service/tests/test_owned_content.py
@@ -0,0 +1,114 @@
+from uuid import uuid4
+import pytest
+from contracts import Owner
+from service_policy import ServicePolicy
+
+
+def test_closed_owner_variants():
+    assert Owner(application_id='pts',kind='application').org_id is None
+    with pytest.raises(ValueError): Owner(application_id='pts',kind='account')
+    with pytest.raises(ValueError): Owner(application_id='pts',kind='application',org_id=uuid4())
+
+
+def test_policy_exact_scope_and_operation():
+    policy=ServicePolicy({'version':1,'services':[{'key':'distinct-secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['metadata'],'scope_kinds':['application']}]})
+    assert policy.authorize('distinct-secret','metadata',Owner(application_id='pts',kind='application'))
+    from fastapi import HTTPException
+    with pytest.raises(HTTPException): policy.authorize('distinct-secret','read',Owner(application_id='pts',kind='application'))
+    with pytest.raises(HTTPException): policy.authorize('distinct-secret','metadata',Owner(application_id='pts-other',kind='application'))
+
+
+def test_policy_configuration_rejects_duplicate_credentials_and_wildcards():
+    record={'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}
+    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record,record]})
+    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record|{'operations':['*']}]})
+
+
+def test_policy_file_requires_exact_permissions(tmp_path):
+    import json
+    path=tmp_path/'policy.json'
+    path.write_text(json.dumps({'version':1,'services':[]}))
+    path.chmod(0o644)
+    with pytest.raises(ValueError):ServicePolicy.load(path)
+    path.chmod(0o600)
+    assert ServicePolicy.load(path).entries==[]
+    link=tmp_path/'symlink';link.symlink_to(path)
+    with pytest.raises(OSError):ServicePolicy.load(link)
+
+
+def test_http_denies_wrong_app_before_repository_or_provider(monkeypatch):
+    import asyncio
+    import httpx
+    import owned_api
+    from main import create_app
+    actor=str(uuid4())
+    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':actor,'operations':['read'],'scope_kinds':['application']}]})
+    class NeverRepository:
+        def __init__(self,db):pass
+        def get(self,*args,**kwargs):raise AssertionError('metadata accessed before policy')
+    monkeypatch.setattr(owned_api,'Repository',NeverRepository)
+    app=create_app(db=object(),storage=object(),policy=policy)
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            for method in ['GET','HEAD']:
+                response=await client.request(method,f'/v2/objects/{uuid4()}/bytes?application_id=leave&kind=application',headers={'X-Service-Key':'secret','Range':'bytes=999999-'})
+                assert response.status_code==403
+                assert response.headers['cache-control']=='private, no-store'
+                assert 'content-range' not in response.headers
+                if method=='GET':assert response.json()=={'error_id':'content.denied','error':'Request could not be completed','details':{}}
+            response=await client.post(f'/v1/objects/{uuid4()}/read',headers={'X-Org-Id':str(uuid4())})
+            assert response.status_code==410
+            assert 'url' not in response.text
+    asyncio.run(run())
+
+
+def test_http_rejects_unpaired_asserted_initiator(monkeypatch):
+    import asyncio
+    import httpx
+    from main import create_app
+    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
+    app=create_app(db=object(),storage=object(),policy=policy)
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret','X-Initiator-Account-Id':str(uuid4())})
+            assert response.status_code==400
+            assert response.json()['error_id']=='content.initiator_evidence_invalid'
+    asyncio.run(run())
+
+
+def test_invalid_policy_types_are_safe_configuration_errors():
+    record={'key':42,'application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}
+    with pytest.raises(ValueError):ServicePolicy({'version':1,'services':[record]})
+
+
+def test_openapi_declares_typed_metadata_binary_and_error_contracts():
+    from main import create_app
+    schema=create_app(db=object(),storage=object()).openapi()
+    metadata=schema['paths']['/v2/objects/{identity}']['get']['responses']
+    assert metadata['200']['content']['application/json']['schema']['$ref'].endswith('/ContentMetadata')
+    binary=schema['paths']['/v2/objects/{identity}/bytes']['get']['responses']
+    assert binary['206']['content']['application/octet-stream']['schema']['format']=='binary'
+    for status in ('400','403','404','409','416','429','503'):
+        assert binary[status]['content']['application/json']['schema']['$ref'].endswith('/ContentErrorResponse')
+    assert '422' not in binary
+    assert schema['components']['schemas']['ContentErrorResponse']['additionalProperties'] is False
+
+
+def test_authorized_unready_read_is_safe_conflict_without_metadata(monkeypatch):
+    import asyncio
+    import httpx
+    import owned_api
+    from fastapi import HTTPException
+    from main import create_app
+    class PendingRepository:
+        def __init__(self,db):pass
+        def get(self,*args,**kwargs):raise HTTPException(409,{'code':'content_not_ready'})
+    monkeypatch.setattr(owned_api,'Repository',PendingRepository)
+    policy=ServicePolicy({'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]})
+    app=create_app(db=object(),storage=object(),policy=policy)
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret'})
+            assert response.status_code==409
+            assert response.json()=={'error_id':'content.not_ready','error':'Request could not be completed','details':{}}
+    asyncio.run(run())
diff --git a/services/content-service/tests/test_provider.py b/services/content-service/tests/test_provider.py
--- a/services/content-service/tests/test_provider.py
+++ b/services/content-service/tests/test_provider.py
@@ -0,0 +1,39 @@
+import hashlib,io
+from pathlib import Path
+import sys
+import pytest
+from botocore.exceptions import ClientError
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
+from provider import Storage
+
+
+def storage(data,etag='"fixed"'):
+    adapter=object.__new__(Storage);adapter.bucket='private'
+    class S3:
+        def get_object(self,**params):
+            self.params=params;self.body=io.BytesIO(data)
+            return {'Body':self.body,'ContentLength':len(data),'ETag':etag,'VersionId':'version-1'}
+        def head_object(self,**params):return {}
+        def copy_object(self,**params):raise AssertionError('overwriting candidate')
+    adapter.client=S3();return adapter
+
+
+def test_fixed_candidate_retains_verified_version_and_closes_body():
+    data=b'%PDF-1.7\n';adapter=storage(data)
+    assert adapter.verify_candidate('sealed',hashlib.sha256(data).hexdigest(),len(data),'application/pdf')=={'bucket':'private','key':'sealed','etag':'"fixed"','version_id':'version-1'}
+    assert adapter.client.body.closed
+    with pytest.raises(ValueError,match='already_exists'):adapter.seal_candidate('staging','sealed','0'*64,9,'application/pdf')
+
+
+@pytest.mark.parametrize('mime,data',[('application/pdf',b'not pdf'),('image/png',b'bad png'),('text/plain',b'\xff'),('application/json',b'not json')])
+def test_candidate_rejects_wrong_media_even_with_matching_hash(mime,data):
+    adapter=storage(data)
+    with pytest.raises((ValueError,UnicodeError)):adapter.verify_candidate('sealed',hashlib.sha256(data).hexdigest(),len(data),mime)
+    assert adapter.client.body.closed
+
+
+def test_fixed_reads_pin_provider_identity_and_range():
+    adapter=storage(b'fixed');obj=adapter.open_fixed({'bucket':'private','key':'sealed','etag':'"fixed"','version_id':'version-1'},1,3)
+    assert adapter.client.params=={'Bucket':'private','Key':'sealed','IfMatch':'"fixed"','VersionId':'version-1','Range':'bytes=1-3'}
+    obj['Body'].close()
+    with pytest.raises(ValueError):adapter.open_fixed({'bucket':'foreign','key':'sealed','etag':'"fixed"'})
diff --git a/services/content-service/tests/test_review_repairs.py b/services/content-service/tests/test_review_repairs.py
--- a/services/content-service/tests/test_review_repairs.py
+++ b/services/content-service/tests/test_review_repairs.py
@@ -0,0 +1,198 @@
+"""Regressions for the first independent Content delivery review."""
+import asyncio
+from contextlib import asynccontextmanager
+import hashlib
+import importlib.util
+import json
+import os
+from pathlib import Path
+from types import SimpleNamespace
+from uuid import uuid4
+
+import httpx
+import pytest
+from fastapi import HTTPException
+from starlette.requests import Request
+from contracts import Owner
+from service_policy import ServicePolicy
+
+ROOT=Path(__file__).resolve().parents[3]
+spec=importlib.util.spec_from_file_location('review_host_policy',ROOT/'platform/deployment/content_policy.py')
+host_policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(host_policy)
+
+def document():
+    return {'version':1,'services':[{'key':'secret','application_id':'pts','executor_actor_id':str(uuid4()),'operations':['read'],'scope_kinds':['application']}]}
+
+def test_non_ascii_service_key_returns_canonical_denial():
+    with pytest.raises(HTTPException) as failure:
+        ServicePolicy(document()).authorize('sëcret','read',Owner(application_id='pts',kind='application'))
+    assert failure.value.status_code==403
+    assert failure.value.detail=={'code':'content_denied'}
+
+
+def test_non_ascii_http_service_header_denies_before_metadata(monkeypatch):
+    import main,owned_api
+    class NeverRepository:
+        def __init__(self,db):pass
+        def get(self,*args):raise AssertionError('unauthorized metadata accessed')
+    monkeypatch.setattr(owned_api,'Repository',NeverRepository)
+    app=main.create_app(db=object(),storage=object(),policy=ServicePolicy(document()))
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers=[(b'X-Service-Key',b'\xffsecret')])
+            assert response.status_code==403
+            assert response.json()=={'error_id':'content.denied','error':'Request could not be completed','details':{}}
+            assert 'content-range' not in response.headers
+    asyncio.run(run())
+
+@pytest.mark.parametrize('target',['runtime','host'])
+@pytest.mark.parametrize('raw',[
+    b'{"version":1,"version":1,"services":[]}',
+    json.dumps(document()).replace('"key": "secret"','"key": "secret", "key": "other"').encode(),
+    b' '*(1024*1024)+json.dumps(document()).encode(),
+    b'{"version":1,"services":[],"bad":"\xff"}',
+    b'{"version":1,"services":[{"key":"sensitive-sentinel"}]}',
+],ids=['duplicate-root','duplicate-entry','oversized','invalid-utf8','invalid-schema'])
+def test_both_policy_parsers_reject_closed_bounded_documents(tmp_path,monkeypatch,target,raw):
+    path=tmp_path/'content-service-policy.json';path.write_bytes(raw);path.chmod(0o600)
+    if target=='host':
+        info=path.stat()
+        monkeypatch.setattr(host_policy.os,'fstat',lambda fd:SimpleNamespace(st_mode=info.st_mode,st_uid=65532))
+        call=lambda:host_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':host_policy.TARGET})
+        expected='content_policy_validation_failed'
+    else:
+        call=lambda:ServicePolicy.load(path)
+        expected='service_policy_invalid'
+    with pytest.raises(ValueError) as failure:call()
+    assert str(failure.value)==expected
+
+@pytest.mark.parametrize('target',['runtime','host'])
+def test_policy_special_descriptors_are_opened_nonblocking_then_rejected(tmp_path,monkeypatch,target):
+    path=tmp_path/'content-service-policy.json';os.mkfifo(path,0o600)
+    real_open=os.open;seen=[]
+    def opened(path,flags):
+        assert flags & os.O_NONBLOCK, 'policy descriptor may block before validation'
+        seen.append(flags)
+        return real_open(path,flags)
+    monkeypatch.setattr(os,'open',opened)
+    with pytest.raises(ValueError):
+        if target=='runtime':ServicePolicy.load(path)
+        else:host_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':host_policy.TARGET})
+    assert len(seen)==1
+
+def test_provider_construction_is_safe_typed_preheader_failure(monkeypatch):
+    import main,owned_api
+    class Repository:
+        def __init__(self,db):pass
+        def get(self,*args):return {'id':str(uuid4())}
+    monkeypatch.setattr(owned_api,'Repository',Repository)
+    async def in_thread(function,*args):return function(*args)
+    monkeypatch.setattr(owned_api,'run_in_threadpool',in_thread)
+    def failed():raise RuntimeError('SENSITIVE-provider-url?key=secret')
+    monkeypatch.setattr(main,'Storage',failed)
+    app=main.create_app(db=object(),policy=ServicePolicy(document()))
+    async def run():
+        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://content') as client:
+            response=await client.get(f'/v2/objects/{uuid4()}/bytes?application_id=pts&kind=application',headers={'X-Service-Key':'secret'})
+            assert response.status_code==503
+            assert response.json()=={'error_id':'content.provider_unavailable','error':'Request could not be completed','details':{}}
+    asyncio.run(run())
+
+def test_openapi_declares_existing_service_and_read_headers():
+    from main import create_app
+    schema=create_app(db=object(),storage=object()).openapi()
+    for path,methods in schema['paths'].items():
+        if not path.startswith('/v2/'):continue
+        for method,operation in methods.items():
+            headers={item['name'].lower():item for item in operation['parameters'] if item['in']=='header'}
+            assert {'x-service-key','x-initiator-actor-id','x-initiator-account-id','x-operation-id'} <= headers.keys()
+            if path.endswith('/bytes'):assert {'range','if-range'} <= headers.keys()
+
+def test_asgi23_disconnect_during_final_send_is_failed():
+    import streaming
+    events=[];started=asyncio.Event()
+    class Upstream:
+        status_code=200;headers={'content-length':'3','etag':'"fixed"'}
+        async def aiter_raw(self,chunk_size):yield b'abc'
+    class Storage:
+        @asynccontextmanager
+        async def open_fixed_async(self,*args):
+            try:yield Upstream()
+            finally:events.append('closed')
+    async def audit(name):events.append(name)
+    async def run():
+        row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abc').hexdigest(),size=3,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
+        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit)
+        async def send(message):
+            if message['type']=='http.response.body' and message.get('body'):
+                started.set();await asyncio.Future()
+        async def receive():
+            await started.wait();return {'type':'http.disconnect'}
+        await response({'type':'http','method':'GET','asgi':{'spec_version':'2.3'}},receive,send)
+    asyncio.run(run())
+    assert events.count('closed')==1
+    assert 'read_failed' in events and 'read_completed' not in events
+    assert streaming.CAPACITY.active==0
+
+@pytest.mark.parametrize('range_value,condition,expected,status,content_range',[
+    (None,None,b'abcdef',200,None),('bytes=1-3','match',b'bcd',206,'bytes 1-3/6'),
+    ('bytes=2-',None,b'cdef',206,'bytes 2-5/6'),('bytes=-2',None,b'ef',206,'bytes 4-5/6'),
+    ('bytes=1-3','"different"',b'abcdef',200,None),
+    ('bytes=1-3','W/"weak"',b'abcdef',200,None),
+])
+def test_prepare_exact_representation_ranges_and_if_range(range_value,condition,expected,status,content_range):
+    import streaming
+    calls=[]
+    row=dict(id=str(uuid4()),sha256=hashlib.sha256(b'abcdef').hexdigest(),size=6,media_type='text/plain',provider_bucket='private',provider_key='sealed',provider_version=None,provider_etag='"fixed"')
+    class Storage:
+        @asynccontextmanager
+        async def open_fixed_async(self,locator,start,end):
+            calls.append((start,end));body=b'abcdef' if start is None else b'abcdef'[start:end+1]
+            class Upstream:
+                status_code=200 if start is None else 206
+                headers={'content-length':str(len(body)),'etag':'"fixed"',**({'content-range':f'bytes {start}-{end}/6'} if start is not None else {})}
+                async def aiter_raw(self,chunk_size):yield body
+            yield Upstream()
+    async def run():
+        headers=[]
+        if range_value:headers.append((b'range',range_value.encode()))
+        if condition:headers.append((b'if-range',(streaming.representation(row) if condition=='match' else condition).encode()))
+        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':headers}),row,Storage())
+        sent=[]
+        async def send(message):
+            if message['type']=='http.response.body':sent.append(message.get('body',b''))
+        async def receive():await asyncio.Future()
+        await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
+        assert response.status_code==status
+        assert b''.join(sent)==expected
+        assert response.headers['content-length']==str(len(expected))
+        assert response.headers.get('content-range')==content_range
+        assert response.headers['etag']==streaming.representation(row)
+        assert response.headers['cache-control']=='private, no-store'
+    asyncio.run(run())
+
+def test_actual_async_s3_signing_pins_version_condition_and_range(monkeypatch):
+    import boto3
+    from botocore.config import Config
+    from urllib.parse import parse_qs
+    from provider import Storage
+    adapter=object.__new__(Storage);adapter.bucket='private'
+    adapter.client=boto3.client('s3',endpoint_url='http://provider.invalid:9000',region_name='local',aws_access_key_id='fixture-key',aws_secret_access_key='fixture-secret',config=Config(signature_version='s3v4',s3={'addressing_style':'path'}))
+    captured=[];client_type=httpx.AsyncClient
+    def respond(request):
+        captured.append(request)
+        query=parse_qs(request.url.query.decode())
+        assert query['versionId']==['fixed-version']
+        assert query['X-Amz-SignedHeaders']==['host;if-match;range']
+        assert request.headers['if-match']=='"fixed"'
+        assert request.headers['range']=='bytes=1-3'
+        assert request.url.path=='/private/owned/sealed/candidate'
+        return httpx.Response(206,content=b'bcd',headers={'etag':'"fixed"','content-range':'bytes 1-3/6'})
+    def client(**kwargs):return client_type(**kwargs,transport=httpx.MockTransport(respond))
+    monkeypatch.setattr(httpx,'AsyncClient',client)
+    async def run():
+        async with adapter.open_fixed_async({'bucket':'private','key':'owned/sealed/candidate','etag':'"fixed"','version_id':'fixed-version'},1,3) as response:
+            assert response.status_code==206 and await response.aread()==b'bcd'
+        assert response.is_closed
+    asyncio.run(run())
+    assert len(captured)==1
diff --git a/services/content-service/tests/test_streaming.py b/services/content-service/tests/test_streaming.py
--- a/services/content-service/tests/test_streaming.py
+++ b/services/content-service/tests/test_streaming.py
@@ -0,0 +1,118 @@
+"""Transport contracts; actual S3/SQL/large transfer proof is a separate root qualifier."""
+import importlib.util
+from pathlib import Path
+import sys
+import pytest
+OWNER=Path(__file__).resolve().parents[1]
+sys.path.insert(0,str(OWNER))
+
+def test_authorized_single_ranges_are_exact():
+    from streaming import byte_range
+    assert byte_range('bytes=2-4',10)==(2,4)
+    assert byte_range('bytes=2-',10)==(2,9)
+    assert byte_range('bytes=-3',10)==(7,9)
+    assert byte_range('bytes=0-99',10)==(0,9)
+
+@pytest.mark.parametrize('value',['bytes=0-1,3-4','bytes=x-2','bytes=-0','items=0-2','bytes=5-2'])
+def test_unsupported_ranges_release_no_bytes(value):
+    from streaming import byte_range,RangeFailure
+    with pytest.raises(RangeFailure):byte_range(value,10)
+
+def test_unsatisfiable_range_is_distinct():
+    from streaming import byte_range,RangeFailure
+    with pytest.raises(RangeFailure) as error:byte_range('bytes=10-',10)
+    assert error.value.status==416
+
+def test_limiter_has_separate_global_and_account_bounds():
+    from streaming import Capacity
+    capacity=Capacity(total=3,per_account=2)
+    a=capacity.acquire('account-a');b=capacity.acquire('account-a')
+    assert capacity.acquire('account-a') is None
+    c=capacity.acquire('account-b');assert c is not None
+    assert capacity.acquire('account-c') is None
+    a();a();assert capacity.acquire('account-a') is not None
+    b();c()
+
+
+def run_transfer(data, digest=None, close_error=False, advertised=None, fail_after=None, send_failure=False):
+    import asyncio, hashlib
+    from contextlib import asynccontextmanager
+    from starlette.requests import Request
+    import streaming
+    events=[];sent=[];size=advertised if advertised is not None else len(data)
+    class Upstream:
+        status_code=200
+        headers={'content-length':str(size),'etag':'"fixed"'}
+        async def aiter_raw(self,chunk_size):
+            for offset in range(0,len(data),2):
+                if fail_after is not None and offset>=fail_after:raise RuntimeError('secret provider URL')
+                yield data[offset:offset+2]
+    class Storage:
+        @asynccontextmanager
+        async def open_fixed_async(self,*args):
+            try:yield Upstream()
+            finally:
+                events.append('closed')
+                if close_error:raise RuntimeError('secret provider URL')
+    async def audit(event):events.append(event)
+    async def execute():
+        row=dict(id='object',sha256=digest or hashlib.sha256(data).hexdigest(),size=size,media_type='text/plain',provider_bucket='bucket',provider_key='key',provider_version=None,provider_etag='"fixed"')
+        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit)
+        async def receive():await asyncio.Future()
+        async def send(message):
+            if message['type']=='http.response.body':
+                sent.append(message.get('body',b''))
+                if send_failure:raise asyncio.CancelledError()
+        try:await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
+        except (streaming.TransferFailure,asyncio.CancelledError):events.append('incomplete')
+    asyncio.run(execute())
+    return b''.join(sent),events
+
+
+def test_digest_failure_withholds_final_bytes_and_releases_capacity():
+    import streaming
+    body,events=run_transfer(b'abcdef',digest='0'*64)
+    assert body==b'abcd'
+    assert 'read_failed' in events and 'read_completed' not in events
+    assert streaming.CAPACITY.active==0
+
+
+def test_complete_body_and_safe_cleanup():
+    import streaming
+    body,events=run_transfer(b'abcdef',close_error=True)
+    assert body==b'abcdef'
+    assert events.count('closed')==1
+    assert events.count('read_completed')==1
+    assert streaming.CAPACITY.active==0
+
+
+def test_truncated_provider_aborts_before_declared_length():
+    body,events=run_transfer(b'abcdef',advertised=8)
+    assert body==b'abcd' and 'read_failed' in events and 'read_completed' not in events
+
+
+def test_post_header_provider_error_never_appends_json_or_provider_details():
+    body,events=run_transfer(b'abcdef',fail_after=4)
+    assert body==b'ab' and 'read_failed' in events
+
+
+def test_cancelled_downstream_closes_provider_and_recovers_permit():
+    import streaming
+    body,events=run_transfer(b'abcdef',send_failure=True)
+    assert body==b'ab' and events.count('closed')==1
+    assert 'read_failed' in events and streaming.CAPACITY.active==0
+
+
+def test_total_deadline_aborts_and_releases_permit(monkeypatch):
+    import streaming
+    monkeypatch.setattr(streaming,'TOTAL_SECONDS',.00000001)
+    body,events=run_transfer(b'abcdef')
+    assert len(body)<6 and 'read_failed' in events and streaming.CAPACITY.active==0
+
+
+def test_active_types_and_untrusted_names_are_download_only():
+    from streaming import safe_headers
+    headers=safe_headers({'media_type':'text/html','id':'object','sha256':'0'*64},'inline','../evil\r\nInjected:yes.html')
+    assert headers['Content-Disposition'].startswith('attachment;')
+    assert '\r' not in headers['Content-Disposition'] and '\n' not in headers['Content-Disposition']
+    assert headers['X-Content-Type-Options']=='nosniff'
diff --git a/services/content-service/tests/test_transport_guard.py b/services/content-service/tests/test_transport_guard.py
--- a/services/content-service/tests/test_transport_guard.py
+++ b/services/content-service/tests/test_transport_guard.py
@@ -0,0 +1,39 @@
+from pathlib import Path
+from types import SimpleNamespace
+import json
+import pytest
+import qualify_transport as driver
+from native_evidence import Evidence
+
+
+def test_foreign_api_rejected_before_private_inputs(monkeypatch):
+    monkeypatch.setattr(driver,'guard',lambda:None)
+    monkeypatch.setattr(driver,'read_private',lambda p:pytest.fail('private input touched'))
+    with pytest.raises(ValueError,match='transport_api_binding_invalid'):
+        driver.binding(SimpleNamespace(api='http://127.0.0.1:55482',fixture='unread'))
+
+
+def test_evidence_retains_partial_inventory_and_refuses_overwrite(tmp_path):
+    path=tmp_path/'proof.json';proof=Evidence(path,{'database':'scratch'})
+    proof.record({'event':'object_resolved','id':'selected-id'});proof.close()
+    assert json.loads(path.read_text())['complete'] is False
+    assert 'selected-id' in Path(str(path)+'.journal').read_text()
+    with pytest.raises(FileExistsError):Evidence(path)
+    assert 'selected-id' in Path(str(path)+'.journal').read_text()
+
+
+def test_container_binding_rejects_unrelated_name_before_docker(monkeypatch):
+    monkeypatch.setattr(driver.subprocess,'check_output',lambda *a,**k:pytest.fail('unrelated Docker inspection'))
+    with pytest.raises(ValueError):driver.frozen_container('kdg','sha256:'+'a'*64)
+
+
+def test_evidence_missing_parent_fails_before_mutation(tmp_path):
+    with pytest.raises(FileNotFoundError):Evidence(tmp_path/'missing'/'proof.json')
+
+
+def test_signed_upload_mapping_preserves_signature_host_and_rejects_foreign_target():
+    target,headers=driver.upload_target('http://content-storage-88a737ddad7b:5000/s3/bucket/key?signature=sentinel')
+    assert target=='http://127.0.0.1:55685/s3/bucket/key?signature=sentinel'
+    assert headers=={'Host':'content-storage-88a737ddad7b:5000'}
+    for value in ('http://foreign:5000/s3/key','https://example.com/key','http://user:secret@127.0.0.1:55685/key'):
+        with pytest.raises(ValueError):driver.upload_target(value)
diff --git a/services/content-service/uv.lock b/services/content-service/uv.lock
--- a/services/content-service/uv.lock
+++ b/services/content-service/uv.lock
@@ -0,0 +1,559 @@
+version = 1
+revision = 5
+requires-python = "==3.15.*"
+
+[[package]]
+name = "agriplatform-content"
+version = "0.1.0"
+source = { virtual = "." }
+dependencies = [
+    { name = "alembic" },
+    { name = "boto3" },
+    { name = "fastapi" },
+    { name = "httpx" },
+    { name = "psycopg", extra = ["binary"] },
+    { name = "pydantic" },
+    { name = "rfc8785" },
+    { name = "sqlalchemy" },
+    { name = "uvicorn" },
+]
+
+[package.dev-dependencies]
+dev = [
+    { name = "pytest" },
+]
+
+[package.metadata]
+requires-dist = [
+    { name = "alembic", specifier = "==1.20.0" },
+    { name = "boto3", specifier = "==1.40.35" },
+    { name = "fastapi", specifier = "==0.143.0" },
+    { name = "httpx", specifier = "==0.28.1" },
+    { name = "psycopg", extras = ["binary"], specifier = "==3.3.6" },
+    { name = "pydantic", specifier = "==2.14.1" },
+    { name = "rfc8785", specifier = "==0.1.4" },
+    { name = "sqlalchemy", specifier = "==2.1.4" },
+    { name = "uvicorn", specifier = "==0.54.0" },
+]
+
+[package.metadata.requires-dev]
+dev = [{ name = "pytest", specifier = "==9.1.1" }]
+
+[[package]]
+name = "alembic"
+version = "1.20.0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "mako" },
+    { name = "sqlalchemy" },
+    { name = "typing-extensions" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/ed/aa/02910bdb8e2f1444f6654d5b296cd827d126f82209050ee7b1000f92ac4b/alembic-1.20.0.tar.gz", hash = "sha256:db505480647bc60386c5369402f4a57a506b7539c9e9ef5e270d45cbbe4939bf", size = 2093272, upload-time = "2026-09-11T19:09:11.126Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/3f/27/78a89b55b0904d222183164e079b4ca56208e94eff1d35ad1f1ad5be9b06/alembic-1.20.0-py3-none-any.whl", hash = "sha256:77eb101048d95f982c0353e9233404889dcd7a6fc244c107836c0e2fc9cf7d9d", size = 268719, upload-time = "2026-09-11T19:09:12.88Z" },
+]
+
+[[package]]
+name = "annotated-doc"
+version = "0.0.5"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/5a/8e/38aa427ed5402449e226975b649c5dc73ccadfefeb95e6aecb8f8ea4b6b6/annotated_doc-0.0.5.tar.gz", hash = "sha256:c7e58ce09192557605d8bbd92836d7e1d520ac9580096042c0bfd197efacf1bb", size = 10758, upload-time = "2026-07-28T13:50:58.129Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/3e/30/e900b21425a860e195f32e37657aa1f7c7f2b1bfb26f03ca209b90933c06/annotated_doc-0.0.5-py3-none-any.whl", hash = "sha256:117bac03a25ede5df5440e855b32d556049ca169ead221505badf432fed4b101", size = 5302, upload-time = "2026-07-28T13:50:57.239Z" },
+]
+
+[[package]]
+name = "annotated-types"
+version = "0.8.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/5f/56/a8120250d128bed162cd73c76d45f6ef9991f3e068f62a8ee060afa3104a/annotated_types-0.8.0.tar.gz", hash = "sha256:13b2beaad985e05e2d6407ee4c4f35590b11f8d693a258a561055cac8f64cab7", size = 15893, upload-time = "2026-07-23T20:16:13.995Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/99/91/8acff4f5e50511b911bbccb72b8628a49c68ce14148cd9f6431094859a90/annotated_types-0.8.0-py3-none-any.whl", hash = "sha256:f072f4d804ea359e4eaf198b1af7a8b0943881a87f31bb764f8bf219bb9419e0", size = 13427, upload-time = "2026-07-23T20:16:12.938Z" },
+]
+
+[[package]]
+name = "anyio"
+version = "4.15.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "idna" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/a9/d2/f4d173e22df740bc37b1db102b386ba719b66e95b0f0d751f556b387e6d2/anyio-4.15.1.tar.gz", hash = "sha256:9f28306018cbd6d329e64a36d58256edff76dd996fe423bc957326e578b82a94", size = 276966, upload-time = "2026-09-05T10:42:39.44Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/12/b8/4bd346e22b28902df4d651910f5242c28d84e4a5c2435ca5c3f797ed7e2e/anyio-4.15.1-py3-none-any.whl", hash = "sha256:6152fdbbf9a77fdec97731721bebf7c4c44f7c29b424b0065826173efc7ed101", size = 132079, upload-time = "2026-09-05T10:42:37.923Z" },
+]
+
+[[package]]
+name = "boto3"
+version = "1.40.35"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "botocore" },
+    { name = "jmespath" },
+    { name = "s3transfer" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/08/d0/9082261eb9afbb88896fa2ce018fa10750f32572ab356f13f659761bc5b5/boto3-1.40.35.tar.gz", hash = "sha256:d718df3591c829bcca4c498abb7b09d64d1eecc4e5a2b6cef14b476501211b8a", size = 111563, upload-time = "2025-09-19T19:41:07.704Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/db/26/08d814db09dc46eab747c7ebe1d4af5b5158b68e1d7de82ecc71d419eab3/boto3-1.40.35-py3-none-any.whl", hash = "sha256:f4c1b01dd61e7733b453bca38b004ce030e26ee36e7a3d4a9e45a730b67bc38d", size = 139346, upload-time = "2025-09-19T19:41:05.929Z" },
+]
+
+[[package]]
+name = "botocore"
+version = "1.40.76"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "jmespath" },
+    { name = "python-dateutil" },
+    { name = "urllib3" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/07/eb/50e2d280589a3c20c3b649bb66262d2b53a25c03262e4cc492048ac7540a/botocore-1.40.76.tar.gz", hash = "sha256:2b16024d68b29b973005adfb5039adfe9099ebe772d40a90ca89f2e165c495dc", size = 14494001, upload-time = "2025-11-18T20:22:59.131Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/7f/6c/522e05388aa6fc66cf8ea46c6b29809a1a6f527ea864998b01ffb368ca36/botocore-1.40.76-py3-none-any.whl", hash = "sha256:fe425d386e48ac64c81cbb4a7181688d813df2e2b4c78b95ebe833c9e868c6f4", size = 14161738, upload-time = "2025-11-18T20:22:55.332Z" },
+]
+
+[[package]]
+name = "certifi"
+version = "2026.10.23"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/fd/11/b524cbd9bbdaca58608e4cf4053fd463417549e1959fa8d3aa18319f9555/certifi-2026.10.23.tar.gz", hash = "sha256:a9895e6e2758b371e0545e321a3a8fd1fcfd9829ada8824a936dfb16aaaf36cd", size = 136225, upload-time = "2026-10-23T11:36:16.478Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/32/d1/a3652fe2c19134d0d15922177821d863cbd7e842d53a21bbe7e8e3a1b5ac/certifi-2026.10.23-py3-none-any.whl", hash = "sha256:e9b54de76e530bb6cf0ccd036787103acb58fd42ba930ea8bf948ddbaa2f61d1", size = 135082, upload-time = "2026-10-23T11:36:14.763Z" },
+]
+
+[[package]]
+name = "click"
+version = "8.5.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/c7/0e/7fa0ef50764b67090eca4114772a2abf8b6148198475e54c660b97caeee6/click-8.5.0.tar.gz", hash = "sha256:ba0d2089de75ea0310e2dde03160e6ca10009947fb95a182f9b54021bb272e34", size = 382235, upload-time = "2026-08-26T13:33:14.56Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/58/50/6c0d534c5f134586a8e1ba4e330569e32f057e33372ae556463212fb4cd3/click-8.5.0-py3-none-any.whl", hash = "sha256:255bc9599cf7748b4b1a446ccc735421bd08a2ae529a8b88597d3de5664ee360", size = 125251, upload-time = "2026-08-26T13:33:12.928Z" },
+]
+
+[[package]]
+name = "colorama"
+version = "0.4.6"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/d8/53/6f443c9a4a8358a93a6792e2acffb9d9d5cb0a5cfd8802644b7b1c9a02e4/colorama-0.4.6.tar.gz", hash = "sha256:08695f5cb7ed6e0531a20572697297273c47b8cae5a63ffc6d6ed5c201be6e44", size = 27697, upload-time = "2022-10-25T02:36:22.414Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/d1/d6/3965ed04c63042e047cb6a3e6ed1a63a35087b6a609aa3a15ed8ac56c221/colorama-0.4.6-py2.py3-none-any.whl", hash = "sha256:4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6", size = 25335, upload-time = "2022-10-25T02:36:20.889Z" },
+]
+
+[[package]]
+name = "fastapi"
+version = "0.143.0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "annotated-doc" },
+    { name = "opentelemetry-api" },
+    { name = "pydantic" },
+    { name = "starlette" },
+    { name = "typing-extensions" },
+    { name = "typing-inspection" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/0b/d7/6a8753ab6c1d432dc53703c3e1b92974a94531b7d047c32bbaae461ea844/fastapi-0.143.0.tar.gz", hash = "sha256:1acffe48206a80917cf7dac21992b5c44b25384e8902bf745c1fd9dabcf6c51f", size = 468391, upload-time = "2026-10-08T12:29:46.54Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/bd/f4/27e386913417ad32aae42bba48b0c0cce40e9ff2fba1a871ca2702c37324/fastapi-0.143.0-py3-none-any.whl", hash = "sha256:3e9395fd35276425b61b516a31fdd7c77fe2af83e41b4da22e30696fb1304c5d", size = 144665, upload-time = "2026-10-08T12:29:44.853Z" },
+]
+
+[[package]]
+name = "h11"
+version = "0.16.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/01/ee/02a2c011bdab74c6fb3c75474d40b3052059d95df7e73351460c8588d963/h11-0.16.0.tar.gz", hash = "sha256:4e35b956cf45792e4caa5885e69fba00bdbc6ffafbfa020300e549b208ee5ff1", size = 101250, upload-time = "2025-04-24T03:35:25.427Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/04/4b/29cac41a4d98d144bf5f6d33995617b185d14b22401f75ca86f384e87ff1/h11-0.16.0-py3-none-any.whl", hash = "sha256:63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86", size = 37515, upload-time = "2025-04-24T03:35:24.344Z" },
+]
+
+[[package]]
+name = "httpcore"
+version = "1.0.9"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "certifi" },
+    { name = "h11" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/06/94/82699a10bca87a5556c9c59b5963f2d039dbd239f25bc2a63907a05a14cb/httpcore-1.0.9.tar.gz", hash = "sha256:6e34463af53fd2ab5d807f399a9b45ea31c3dfa2276f15a2c3f00afff6e176e8", size = 85484, upload-time = "2025-04-24T22:06:22.219Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/7e/f5/f66802a942d491edb555dd61e3a9961140fd64c90bce1eafd741609d334d/httpcore-1.0.9-py3-none-any.whl", hash = "sha256:2d400746a40668fc9dec9810239072b40b4484b640a8c38fd654a024c7a1bf55", size = 78784, upload-time = "2025-04-24T22:06:20.566Z" },
+]
+
+[[package]]
+name = "httpx"
+version = "0.28.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "anyio" },
+    { name = "certifi" },
+    { name = "httpcore" },
+    { name = "idna" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/b1/df/48c586a5fe32a0f01324ee087459e112ebb7224f646c0b5023f5e79e9956/httpx-0.28.1.tar.gz", hash = "sha256:75e98c5f16b0f35b567856f597f06ff2270a374470a5c2392242528e3e3e42fc", size = 141406, upload-time = "2024-12-06T15:37:23.222Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/2a/39/e50c7c3a983047577ee07d2a9e53faf5a69493943ec3f6a384bdc792deb2/httpx-0.28.1-py3-none-any.whl", hash = "sha256:d909fcccc110f8c7faf814ca82a9a4d816bc5a6dbfea25d6591d6985b8ba59ad", size = 73517, upload-time = "2024-12-06T15:37:21.509Z" },
+]
+
+[[package]]
+name = "idna"
+version = "3.20"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/f5/08/8eea9d4b8302028f3abb2c0813953f7aec26d33b7a8960ed760e65ff29fa/idna-3.20.tar.gz", hash = "sha256:a7db850025b95ded1eae8a46181a1a6c56c92c96f0e2b005d9ff8dc0210cab44", size = 216463, upload-time = "2026-09-17T14:11:04.752Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/58/a2/bb081bab032533a855d44de1d56f8e8426114ff1ba5d1f07a438a0a654f8/idna-3.20-py3-none-any.whl", hash = "sha256:ab7ae7122974553370f0bdb919e1a960b2cd1bc1ef0276416d896db81c14582c", size = 69583, upload-time = "2026-09-17T14:11:03.168Z" },
+]
+
+[[package]]
+name = "iniconfig"
+version = "2.3.1"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/01/e1/2069291243c926a2ff1cd706c7f3eeb9b62144bf60f77c9fb9ff2fb26bd3/iniconfig-2.3.1.tar.gz", hash = "sha256:67f4b9c50da0dedf52af349e7749a80a9057a5031199791b906c3bb3ae878960", size = 21209, upload-time = "2026-10-06T22:48:38.076Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/56/43/4ca9e49d27a1fcf6bece6f6aec0ea46bb9112489b93d4b688fb415457bdb/iniconfig-2.3.1-py3-none-any.whl", hash = "sha256:9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7", size = 7552, upload-time = "2026-10-06T22:48:36.959Z" },
+]
+
+[[package]]
+name = "jmespath"
+version = "1.1.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/d3/59/322338183ecda247fb5d1763a6cbe46eff7222eaeebafd9fa65d4bf5cb11/jmespath-1.1.0.tar.gz", hash = "sha256:472c87d80f36026ae83c6ddd0f1d05d4e510134ed462851fd5f754c8c3cbb88d", size = 27377, upload-time = "2026-01-22T16:35:26.279Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/14/2f/967ba146e6d58cf6a652da73885f52fc68001525b4197effc174321d70b4/jmespath-1.1.0-py3-none-any.whl", hash = "sha256:a5663118de4908c91729bea0acadca56526eb2698e83de10cd116ae0f4e97c64", size = 20419, upload-time = "2026-01-22T16:35:24.919Z" },
+]
+
+[[package]]
+name = "mako"
+version = "1.4.3"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "markupsafe" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/5a/09/e07c4b5579a79f4b16f8d4f29f6c54514ac787c4ad506b8c4f28a0e6b0bf/mako-1.4.3.tar.gz", hash = "sha256:cd6537fe88d5fec315c55c2f8529bc4ce7a9a352ad7db3eeaa6a66e2dd4ec37a", size = 412799, upload-time = "2026-09-22T20:54:31.509Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/6d/a0/053d6af3e8f871e0073b4a36732d9e65be77a72e5434c31b94f6af78a6bb/mako-1.4.3-py3-none-any.whl", hash = "sha256:723296007c870bfd6b3f0c3230dba7198096e5269297ebf5e4eff9e7ffa39d4f", size = 80164, upload-time = "2026-09-22T20:54:33.128Z" },
+]
+
+[[package]]
+name = "markupsafe"
+version = "3.0.4"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/38/9b/e422a865e1d5d57d0e509b4e0bf1c1a70a7f6382c29a5aa428df994c8bc8/markupsafe-3.0.4.tar.gz", hash = "sha256:2e9ad7dd851bf45fab9f75cbff4cb493fee9979e8d8c7c9c3ee119022518edd6", size = 153777, upload-time = "2026-10-02T23:07:22.29Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/a9/30/54d11c8ca027114898cab97421fb39e4ffd9ddf47cdbc44df2ec76722da9/markupsafe-3.0.4-cp315-cp315-android_24_arm64_v8a.whl", hash = "sha256:737c9c3981998eba27f11786f84fddcbabc74068b72a4a1f454ea02094b57b65", size = 12791, upload-time = "2026-10-02T23:06:10.485Z" },
+    { url = "https://files.pythonhosted.org/packages/10/6d/97c913e253a14bd3cd0e15a5c56d13203b823fa7ee32498342896a072dc4/markupsafe-3.0.4-cp315-cp315-android_24_x86_64.whl", hash = "sha256:489505b03f692c3f376394e49194fa7a7f9e8558d6e293a7056a0032b0c38163", size = 12527, upload-time = "2026-10-02T23:06:11.834Z" },
+    { url = "https://files.pythonhosted.org/packages/26/f9/b86d032042a4d597d9e1997f0e5f63a3eedaf11258e0a05760b0a0a826ea/markupsafe-3.0.4-cp315-cp315-ios_13_0_arm64_iphoneos.whl", hash = "sha256:077293e425f28ec737dbcad442a71752e28f8ae27cde3d68acd1fb212091cd92", size = 11602, upload-time = "2026-10-02T23:06:13.122Z" },
+    { url = "https://files.pythonhosted.org/packages/f2/dc/73c14c1eedf0ac5fa3292ba43435e6c49d2c2050f33cebde541f8f4807f1/markupsafe-3.0.4-cp315-cp315-ios_13_0_arm64_iphonesimulator.whl", hash = "sha256:9348cbb300d224fe3b89793262cb093504d4ae927004468463f745188a193e4a", size = 11817, upload-time = "2026-10-02T23:06:14.227Z" },
+    { url = "https://files.pythonhosted.org/packages/8f/69/2c2fcaa5fcee22d72c7819c0d536fd181c74a688e6143845419579cd2863/markupsafe-3.0.4-cp315-cp315-ios_13_0_x86_64_iphonesimulator.whl", hash = "sha256:b807e598953730f82e4eae3bd30f6a122cf6b31c398c6b504c0e04c13c170429", size = 11446, upload-time = "2026-10-02T23:06:15.574Z" },
+    { url = "https://files.pythonhosted.org/packages/88/54/9e5ec76c62e6e2834d5a93623018c943e8b3bb41d663e3fd4c03303b9b85/markupsafe-3.0.4-cp315-cp315-macosx_10_15_x86_64.whl", hash = "sha256:799c39bdf5e2f1292fedd3009f7b3c9e760f10b2420cb9638d56920840ff6db8", size = 11719, upload-time = "2026-10-02T23:06:16.701Z" },
+    { url = "https://files.pythonhosted.org/packages/96/24/3ec292b44064c16229e064d770b2625bd8ea941aa61f44905a9fa44942c0/markupsafe-3.0.4-cp315-cp315-macosx_11_0_arm64.whl", hash = "sha256:ae9dcb8fbe244cb82f8a6458b455b927a03685e383d9bacf1ea5ce180b96dc97", size = 12075, upload-time = "2026-10-02T23:06:17.855Z" },
+    { url = "https://files.pythonhosted.org/packages/aa/85/b64fdb1f304848518742136983c24e96d967bfb59a0ea160e92736901ab0/markupsafe-3.0.4-cp315-cp315-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:4bced6e2a6dba6a28f7dd3c6ce14df1b2dd495923f16ea484cad03decd463b2b", size = 24656, upload-time = "2026-10-02T23:06:18.963Z" },
+    { url = "https://files.pythonhosted.org/packages/9c/18/23997d4c65b355da6390d61cd56e0ab3befd6ba8dda25cb40c602bd0fa6b/markupsafe-3.0.4-cp315-cp315-manylinux2014_armv7l.manylinux_2_17_armv7l.manylinux_2_31_armv7l.whl", hash = "sha256:3882fb412298575bae3b9c46868251f15cc69307359f87bb1b382e53d6e5a2c9", size = 27737, upload-time = "2026-10-02T23:06:20.117Z" },
+    { url = "https://files.pythonhosted.org/packages/d4/36/35998dead3c6af88c38265a56e58100211f036234ab88eb2283fd4cbce44/markupsafe-3.0.4-cp315-cp315-manylinux2014_ppc64le.manylinux_2_17_ppc64le.manylinux_2_28_ppc64le.whl", hash = "sha256:04e7902ba80ee4bac1d50a549606527a1dcf0476cd81403db41099d3b60ec653", size = 25003, upload-time = "2026-10-02T23:06:21.284Z" },
+    { url = "https://files.pythonhosted.org/packages/82/96/ef49135ce260db4ca4a12b119ed468449cd248db6b1468e2112b546d7a2e/markupsafe-3.0.4-cp315-cp315-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:925f929d6b59a8b3f8b8c6ac363cd0af7eecc81efb3071770b3c6717c450a369", size = 23111, upload-time = "2026-10-02T23:06:22.524Z" },
+    { url = "https://files.pythonhosted.org/packages/50/7d/83126e338bd88c17a220668235368ad719fd4638e426739858cbb8508f77/markupsafe-3.0.4-cp315-cp315-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:f68edfc67aabac33708941f26f22a7b8e9f81429bc0cf249fcf7d66b23af8d19", size = 22403, upload-time = "2026-10-02T23:06:23.785Z" },
+    { url = "https://files.pythonhosted.org/packages/83/dd/daf7e420de23c8206c365204e7b85e1251d8e19d34196a56336f316e5ed2/markupsafe-3.0.4-cp315-cp315-musllinux_1_2_aarch64.whl", hash = "sha256:e5c802729725bd07e2bc3ab7b76dc7e0bbfc53129d8f1eb1c002c24cf774717e", size = 24083, upload-time = "2026-10-02T23:06:25.037Z" },
+    { url = "https://files.pythonhosted.org/packages/19/3c/11eecdc06bc44ad5570350085b572ebf049e8f9a38d1ece6d76640b739cd/markupsafe-3.0.4-cp315-cp315-musllinux_1_2_armv7l.whl", hash = "sha256:55ffd6ce583d97dc71dc92e930324c8c0d25aea7e3ade6ae54ef77cedb096811", size = 22931, upload-time = "2026-10-02T23:06:26.328Z" },
+    { url = "https://files.pythonhosted.org/packages/0d/9e/ac0fd77f2a726e56ecc3ca0235d095feace1358d1b822406c2a2ef26a4dc/markupsafe-3.0.4-cp315-cp315-musllinux_1_2_ppc64le.whl", hash = "sha256:2cb3dd71fc6be918ad4264346a8ed69485f9b7ed7bf35495d8e22807cd6b8bea", size = 24299, upload-time = "2026-10-02T23:06:27.742Z" },
+    { url = "https://files.pythonhosted.org/packages/d7/09/c6bd842ad58ff5b3bc76eeed7e9a42a6f11adc5d090ec697b72c9672731e/markupsafe-3.0.4-cp315-cp315-musllinux_1_2_riscv64.whl", hash = "sha256:94f5407f7bc64fa6463906b896f9904beeeb7dd8dc116ee8e9056c8714ff9916", size = 21948, upload-time = "2026-10-02T23:06:29.274Z" },
+    { url = "https://files.pythonhosted.org/packages/a3/46/82f586711fed61e86faa1ee1bc317d68cd45a10c8bdbe3f7d1fdf9026ad8/markupsafe-3.0.4-cp315-cp315-musllinux_1_2_x86_64.whl", hash = "sha256:2dad610540cb2e6272855c178f08ae9a1c7ac258a7fb71660553a5f104b42741", size = 23150, upload-time = "2026-10-02T23:06:30.583Z" },
+    { url = "https://files.pythonhosted.org/packages/19/2d/2dfdce99318abbfa26925195fbc17db188c46a1ec6457be121b6f9cfeb42/markupsafe-3.0.4-cp315-cp315-win32.whl", hash = "sha256:03470d1a8268e692ecf79ecd565593e59d44219377a7ead61f1f1b94c1f7ff6b", size = 14269, upload-time = "2026-10-02T23:06:31.949Z" },
+    { url = "https://files.pythonhosted.org/packages/5b/ec/6000fd82e8791e58fcd0456ec20f098957e2b03d5ed02eb73241a577c0ba/markupsafe-3.0.4-cp315-cp315-win_amd64.whl", hash = "sha256:d882a373d8093c2941e01291b7ced96e9cbe4781da9a7751ca7e6c70385e5214", size = 14496, upload-time = "2026-10-02T23:06:33.258Z" },
+    { url = "https://files.pythonhosted.org/packages/bc/66/e73bd5016421d5d6e2fb6de7dd609f9de020942ac8c626526bd8c6eeaf82/markupsafe-3.0.4-cp315-cp315-win_arm64.whl", hash = "sha256:353bd63081912ab8cfa6a0c7d185934cdf8426f04c618bba6bc4b394f2069b67", size = 14361, upload-time = "2026-10-02T23:06:34.539Z" },
+    { url = "https://files.pythonhosted.org/packages/90/df/cb8c3dc98d313a951df2f8968f44e4cb5643df6d3cab749a530ce2f7d972/markupsafe-3.0.4-cp315-cp315t-macosx_10_15_x86_64.whl", hash = "sha256:c61750fadcd119d0825bcb7d7d675dd264dcc89cc05292aab5be68ebdbb374ad", size = 11760, upload-time = "2026-10-02T23:06:35.807Z" },
+    { url = "https://files.pythonhosted.org/packages/d6/bb/4af9b3ca0753d654ac75f9531d5bd741bb77ca6e696f36807c475ffc099a/markupsafe-3.0.4-cp315-cp315t-macosx_11_0_arm64.whl", hash = "sha256:1c0df495a977d10460a94941799c72d5b5ab03d3858d949b55b5a66c8f371c99", size = 12108, upload-time = "2026-10-02T23:06:37.089Z" },
+    { url = "https://files.pythonhosted.org/packages/3f/d4/b56429313aee5fd59b079c3df5615299959e25e7113eb6d8caadbdd7d38a/markupsafe-3.0.4-cp315-cp315t-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:02fa4acbc6a3fc5c693c34d4dd8c1130b7fe99cc915181b0ddd6f72aeb296002", size = 25762, upload-time = "2026-10-02T23:06:38.419Z" },
+    { url = "https://files.pythonhosted.org/packages/65/f5/34c181e891aa4f7d59c918584672e0c5eb7fffe76c1387d1246008bf4081/markupsafe-3.0.4-cp315-cp315t-manylinux2014_armv7l.manylinux_2_17_armv7l.manylinux_2_31_armv7l.whl", hash = "sha256:05295589e619b9bed252a86b532b8e27350abc372d18ba89b59375325e91ec1e", size = 28400, upload-time = "2026-10-02T23:06:39.819Z" },
+    { url = "https://files.pythonhosted.org/packages/ce/b5/ad14694fd0ac9a5ce30bc6498f2999378f418583dd1679cca5a1b512957e/markupsafe-3.0.4-cp315-cp315t-manylinux2014_ppc64le.manylinux_2_17_ppc64le.manylinux_2_28_ppc64le.whl", hash = "sha256:be6cb0c799abb0e2ba3e618e6d28ddddf7e485f6c2ce938dfa237daf3905072c", size = 25946, upload-time = "2026-10-02T23:06:41.381Z" },
+    { url = "https://files.pythonhosted.org/packages/d6/a8/26b606445387d0ceb1eb1f21840094b84e4e3c3c3983d80d10b89823b490/markupsafe-3.0.4-cp315-cp315t-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:26e9867520db70d37f7fb421a7f0d8adb40171011fb84ce869afa1a83370dfa8", size = 23634, upload-time = "2026-10-02T23:06:42.748Z" },
+    { url = "https://files.pythonhosted.org/packages/39/a2/b8814de672f1f0094d498bf646f2fec9d6356b503d28ef500b71c5095377/markupsafe-3.0.4-cp315-cp315t-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:f03460ff076f70ab595bb45a0205ccea1971443575b6920c52e755dec2b3fbfe", size = 23488, upload-time = "2026-10-02T23:06:44.176Z" },
+    { url = "https://files.pythonhosted.org/packages/db/c7/287223376fb73335a3cc5d6eb22c6ab01358cf33945a9c39c06b9dac3f4b/markupsafe-3.0.4-cp315-cp315t-musllinux_1_2_aarch64.whl", hash = "sha256:436e3ffc6310d3c41878c601db29098102fe5d8a467c49da4a4125254e0980f2", size = 25037, upload-time = "2026-10-02T23:06:45.646Z" },
+    { url = "https://files.pythonhosted.org/packages/f9/29/4df8355e313426d19e62ba33e0253c009ca12a0894ee77d67fa67255361c/markupsafe-3.0.4-cp315-cp315t-musllinux_1_2_armv7l.whl", hash = "sha256:4e2c4809c14559aa7ef426f27fb35afbb38104c349a903bf8f3600456764bb38", size = 23543, upload-time = "2026-10-02T23:06:47.264Z" },
+    { url = "https://files.pythonhosted.org/packages/71/e5/8377731e8495668dcc768f645e717df18318c841edaf023a99395f6da9b4/markupsafe-3.0.4-cp315-cp315t-musllinux_1_2_ppc64le.whl", hash = "sha256:da2af0d7aebfc2074080d72efa6ab8317c62481ef1f896f65d9999c1c01f4494", size = 25282, upload-time = "2026-10-02T23:06:48.795Z" },
+    { url = "https://files.pythonhosted.org/packages/ed/5f/373456e37ceb1478d657d6fe769cbe0a39f0a8dfc1548eeb19c471eefdd9/markupsafe-3.0.4-cp315-cp315t-musllinux_1_2_riscv64.whl", hash = "sha256:aa2c838cc024642cc04c6854232f32b43e5e22833dd11119c1766c7873b8370d", size = 22993, upload-time = "2026-10-02T23:06:50.31Z" },
+    { url = "https://files.pythonhosted.org/packages/d7/93/2cbd5628435afb6f541bbaced4bce0c2edac4b09a142e6e928b8b0da9858/markupsafe-3.0.4-cp315-cp315t-musllinux_1_2_x86_64.whl", hash = "sha256:b91cc9d336957239ff200f30097e6fea2dc6d6fb3c81e853eaa09eac904fd894", size = 23712, upload-time = "2026-10-02T23:06:51.759Z" },
+    { url = "https://files.pythonhosted.org/packages/81/99/157e10966b033b363aeda5263e82596ee232a0b1d082fdbf90aa417ff083/markupsafe-3.0.4-cp315-cp315t-win32.whl", hash = "sha256:e49fb0d1ce92cfa0cb198cc5b1b11cdf9d0638658e2a2db2687e39db7c87fc78", size = 14300, upload-time = "2026-10-02T23:06:53.241Z" },
+    { url = "https://files.pythonhosted.org/packages/33/05/55884815414c9706a23deca150b72c25a62109e65b0b6ce232077802c719/markupsafe-3.0.4-cp315-cp315t-win_amd64.whl", hash = "sha256:4f6e0852a0283b1b1fd776eeb7b766a5f440b3e2bd31ab51af3b400585f3965c", size = 14522, upload-time = "2026-10-02T23:06:54.729Z" },
+    { url = "https://files.pythonhosted.org/packages/92/f9/ecbde7149e95b8a0f18e16d5d747f7dc06049d5da2e4f77f6f5e4a1f46a8/markupsafe-3.0.4-cp315-cp315t-win_arm64.whl", hash = "sha256:39dbacefc411633db5b4378b066a9aca70a3d7e2922c9e578d825f844026eeba", size = 14417, upload-time = "2026-10-02T23:06:56.246Z" },
+]
+
+[[package]]
+name = "opentelemetry-api"
+version = "1.45.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "typing-extensions" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/2e/02/6e0ae9cc61bd3169d401077b507b3ebc344745171e1051ab430be012dcd9/opentelemetry_api-1.45.1.tar.gz", hash = "sha256:aa38ed19bcc084ba42782a73255b3582283eced7ad6dddbd6695189e69adfb75", size = 72804, upload-time = "2026-10-06T17:32:58.133Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/1e/41/f7dcf80b81ee8e71c1a2b59f14208bc723edbd89ed027a73b175abf6348e/opentelemetry_api-1.45.1-py3-none-any.whl", hash = "sha256:b31553efa588ae44bc306f863c785c5333a9ecc091248c6ee68b4b6c87fdedfb", size = 60256, upload-time = "2026-10-06T17:32:33.506Z" },
+]
+
+[[package]]
+name = "packaging"
+version = "26.3"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/7d/fa/3944b40b07da9ce895c0e6303a5ab7d53da063554f534556b134a54d6093/packaging-26.3.tar.gz", hash = "sha256:94edc256424af38762eb31306eed28beb9f0efc50a8837492c9d6fd6004aed79", size = 313412, upload-time = "2026-08-04T18:15:28.737Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/63/34/ba1c580383c9eada3711951fef0795c80b829a078d72188184bcab9dd527/packaging-26.3-py3-none-any.whl", hash = "sha256:d7193f7c8e4e93f444fde0262bf90af30e16fa0ad0ad44cb553c87339b23cd1c", size = 129956, upload-time = "2026-08-04T18:15:27.159Z" },
+]
+
+[[package]]
+name = "pluggy"
+version = "1.7.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/bf/db/7fc19e6f2dc92a966727031389fc2e08b558f0f25eb7403c1119ad4713cd/pluggy-1.7.0.tar.gz", hash = "sha256:d1eaa46ebb595891b860ab086b4d09c8588af65ebd4361b8e8f4bb8920b90ba8", size = 123304, upload-time = "2026-10-15T09:50:58.343Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/40/9e/2b38731e0fc536806f16490e1a12d7f0dc2a1235aa8cc07bcc75416a7daa/pluggy-1.7.0-py3-none-any.whl", hash = "sha256:7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec", size = 27082, upload-time = "2026-10-15T09:50:56.808Z" },
+]
+
+[[package]]
+name = "psycopg"
+version = "3.3.6"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "tzdata", marker = "sys_platform == 'win32'" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/76/26/3ea4ca5eaea1c0debcdf7ee7c1613fbe721dc27a03c461c0817ffd8a0601/psycopg-3.3.6.tar.gz", hash = "sha256:c081f2250df751a943036e42db6df4571c66cd0aabe8291a7a506512b12007d2", size = 168171, upload-time = "2026-09-18T13:22:55.152Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/4e/de/748bd7609c71cae5d737f0ba9192f19329f70180ecda8fff3cac02c5abe3/psycopg-3.3.6-py3-none-any.whl", hash = "sha256:a1db9f7148b06a28606767efaca51fa6f9398c5c0a3810519be69d7000bdb631", size = 215490, upload-time = "2026-09-18T13:15:29.374Z" },
+]
+
+[package.optional-dependencies]
+binary = [
+    { name = "psycopg-binary", marker = "implementation_name != 'pypy'" },
+]
+
+[[package]]
+name = "psycopg-binary"
+version = "3.3.6"
+source = { registry = "https://pypi.org/simple" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/0e/b1/a372b9c02aea50148e71c9853e19efca8fa5ae2010a8e27243b9b8f790c0/psycopg_binary-3.3.6-cp315-cp315-macosx_10_15_x86_64.whl", hash = "sha256:bf8c8481d026b85dd70c5fa7dde85b2333aed0b32a2602bcd38a900cbd78a49c", size = 4719571, upload-time = "2026-09-18T13:21:41.437Z" },
+    { url = "https://files.pythonhosted.org/packages/65/7c/811e3828c6b82e2f10c6c9cdd963cfc66f3e024026e5a69ac18530bad984/psycopg_binary-3.3.6-cp315-cp315-macosx_11_0_arm64.whl", hash = "sha256:b599defe9190b17e9907c8b4d114c181e702c87efcd1b8a0ad40971cdcc4634a", size = 4781230, upload-time = "2026-09-18T13:21:49.516Z" },
+    { url = "https://files.pythonhosted.org/packages/3e/15/9a784eed813ea9e97c294af3ead63d02b7b203502c66380336c50065e441/psycopg_binary-3.3.6-cp315-cp315-manylinux2014_ppc64le.manylinux_2_17_ppc64le.whl", hash = "sha256:b8ece331509f7a975b90501f41e83ad905e4141753fedf3f2711b2bc70a8efbc", size = 5566111, upload-time = "2026-09-18T13:21:58.089Z" },
+    { url = "https://files.pythonhosted.org/packages/68/16/47194e002007c27337b11e49bf459c4b19727463f9aff2e1a90917bcc806/psycopg_binary-3.3.6-cp315-cp315-manylinux2014_x86_64.manylinux_2_17_x86_64.whl", hash = "sha256:c61617eaae0112ca154da87ffb99b73af2c74067acac28dfb9a4455b019dff2e", size = 5249963, upload-time = "2026-09-18T13:22:06.695Z" },
+    { url = "https://files.pythonhosted.org/packages/53/84/5dcf9f310b11f0675cd860c6b2c70f58ce61798a3ee3f6f962b53fa358ca/psycopg_binary-3.3.6-cp315-cp315-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:c6d19cb4999d03231e8730a5f66c8f5068bc3b532677eb39dab0f600bff3e312", size = 6847925, upload-time = "2026-09-18T13:22:13.088Z" },
+    { url = "https://files.pythonhosted.org/packages/f3/06/1957a06dc22963c418c27b284929579de84f29c37ad1abe6dc6ee9e8cf25/psycopg_binary-3.3.6-cp315-cp315-manylinux_2_38_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:e8cbb54454dbf1bbf2ff08dd7693e8d94ac94b1a20f70f4b3b813d52ecb5cbc1", size = 5087720, upload-time = "2026-09-18T13:22:17.959Z" },
+    { url = "https://files.pythonhosted.org/packages/21/43/ac07d042bae99b57bf123bb473632f29af544008094da0ffd285ab8011e2/psycopg_binary-3.3.6-cp315-cp315-musllinux_1_2_aarch64.whl", hash = "sha256:dc75da5a20951049f7b773145f998f69d181adad9c58a0ff36e0cf1d73c10e10", size = 4613412, upload-time = "2026-09-18T13:22:26.719Z" },
+    { url = "https://files.pythonhosted.org/packages/aa/b1/019156fbeafcefb4cccc9d109de4699493bceb8313c7545c8349e089dfbc/psycopg_binary-3.3.6-cp315-cp315-musllinux_1_2_ppc64le.whl", hash = "sha256:955e3dd94da361e052d2e49acf591017158dc8f8ed2c8a42c2e3943403c39dc2", size = 4292618, upload-time = "2026-09-18T13:22:33.042Z" },
+    { url = "https://files.pythonhosted.org/packages/5d/0f/62113dc6b1df65983a1f2fc816c04b1edfa22f2ae9d4abee74ed267f4a96/psycopg_binary-3.3.6-cp315-cp315-musllinux_1_2_riscv64.whl", hash = "sha256:c7753871eb57e6a5f4646f6168590c6653073dea5e9e720b201c8875332df4c8", size = 4027121, upload-time = "2026-09-18T13:22:38.334Z" },
+    { url = "https://files.pythonhosted.org/packages/5d/d5/cf0cbd1ea5a7d8167fe2c6953efde19101f7b193bd61a23e6d622ad6854c/psycopg_binary-3.3.6-cp315-cp315-musllinux_1_2_x86_64.whl", hash = "sha256:303732e798fe6729f8e12021b9c96107df8e95ecec4dd487c67b98ec2a59435e", size = 4336388, upload-time = "2026-09-18T13:22:45.576Z" },
+    { url = "https://files.pythonhosted.org/packages/98/33/e2a5b36edf8aa422f6fa4b894756eb33dc93b36df5f65121280bb8b929c4/psycopg_binary-3.3.6-cp315-cp315-win_amd64.whl", hash = "sha256:2f122603f36050937982abf9668d8bc4769a79f7c93a65013b1c49f1cab7b56b", size = 3756154, upload-time = "2026-09-18T13:22:51.283Z" },
+]
+
+[[package]]
+name = "pydantic"
+version = "2.14.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "annotated-types" },
+    { name = "pydantic-core" },
+    { name = "typing-extensions" },
+    { name = "typing-inspection" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/7c/0b/8e10b2e693af8ec54346a14caf36221334775975a747c9ceaa3f8371d96d/pydantic-2.14.1.tar.gz", hash = "sha256:94f478203dd03404682a1ada216965651dd74b1d2d5ffd62e00e0837caab5c26", size = 900362, upload-time = "2026-10-11T18:37:55.396Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/35/ea/a56b9fe5066f3537b7882f77e9c5dfb26d8c2eefdaed9b5fc73d57b4dc22/pydantic-2.14.1-py3-none-any.whl", hash = "sha256:9195d967ec791692a04438115466764fb8b9a27b31f14a760437694f40d6b454", size = 488106, upload-time = "2026-10-11T18:37:53.437Z" },
+]
+
+[[package]]
+name = "pydantic-core"
+version = "2.50.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "typing-extensions" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/a6/24/af4ec4be49fbc810f35b0bdcacc3d433b56bbfa469fd3bfd4ae116cd9bf1/pydantic_core-2.50.1.tar.gz", hash = "sha256:e50d7b94baac6c7d09927fa5ca5800a0c7ee5015c7fcff65beb3a1931b5a6e09", size = 513515, upload-time = "2026-10-11T18:35:44.82Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/b2/84/23984b763d8862a02a13d27a44b6e8169428fd85ecfed88f54c29108604d/pydantic_core-2.50.1-cp315-cp315-macosx_10_12_x86_64.whl", hash = "sha256:8a6791afa2245e6c6b180122d105941644f5bd410bb18623b408808cc41a3102", size = 2224599, upload-time = "2026-10-11T18:34:04.016Z" },
+    { url = "https://files.pythonhosted.org/packages/4d/90/a63cf8586abc1d1a3f6d9b18f0224789ebf003851f092ebda3c7c863fd32/pydantic_core-2.50.1-cp315-cp315-macosx_11_0_arm64.whl", hash = "sha256:84f34323a61a365b4e9295de6028474754829aaddd59c7bf1a040e7487ef8f3c", size = 2024191, upload-time = "2026-10-11T18:34:05.901Z" },
+    { url = "https://files.pythonhosted.org/packages/a6/6a/f34bff9808ffb4907fbf5f5040457d253cacf2da7fce9efbc99ca1b1a44d/pydantic_core-2.50.1-cp315-cp315-manylinux_2_17_aarch64.manylinux2014_aarch64.whl", hash = "sha256:23edad659e8dbd8ca7e4e877fe6c81573abbdf215bd25a68b53e1272f58b80c7", size = 2048252, upload-time = "2026-10-11T18:34:07.757Z" },
+    { url = "https://files.pythonhosted.org/packages/b2/54/13f419bf1eb59852003818e25935aaf175687d978f4c4bca70e08fe40a3b/pydantic_core-2.50.1-cp315-cp315-manylinux_2_17_armv7l.manylinux2014_armv7l.whl", hash = "sha256:3a5fce22f1e87d181e924e12da7d81cfe031fb3881a5ddf26ad28f141756ca43", size = 2173376, upload-time = "2026-10-11T18:34:09.592Z" },
+    { url = "https://files.pythonhosted.org/packages/6d/6c/b5a34d24cd0c81669d8f8339d74e6815abcf2f8fb48ab4b49b84c09be1d5/pydantic_core-2.50.1-cp315-cp315-manylinux_2_17_ppc64le.manylinux2014_ppc64le.whl", hash = "sha256:c73622ef819328873b53109ee4f77ceb598bffedd02daf916102be3228866b78", size = 2364559, upload-time = "2026-10-11T18:34:11.534Z" },
+    { url = "https://files.pythonhosted.org/packages/eb/8d/d64d6216a8df365082665927ff923f183056f9049fee08e9777c9ac05296/pydantic_core-2.50.1-cp315-cp315-manylinux_2_17_s390x.manylinux2014_s390x.whl", hash = "sha256:ce8c25ca38cc0e3d7753ba180808de2c0c8cb24eae0df64491e40921454e9831", size = 2444697, upload-time = "2026-10-11T18:34:13.535Z" },
+    { url = "https://files.pythonhosted.org/packages/b8/0d/1b1149f60a00ea21ba5f70e28acbd40feb4598af414f80f53c921fac07c9/pydantic_core-2.50.1-cp315-cp315-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", hash = "sha256:7689580e72a642ab5ec64d5f55b2e33636fa43b4ebe63c0c2c965ef307c7d1aa", size = 2159961, upload-time = "2026-10-11T18:34:15.56Z" },
+    { url = "https://files.pythonhosted.org/packages/1e/35/f236549299dcc78e71e945495d7ec67e78d20844d0999c60601685003031/pydantic_core-2.50.1-cp315-cp315-manylinux_2_31_riscv64.whl", hash = "sha256:d5c0e32fdbce7f1e8ef4d11f655694bf5f4175c757a9f1dc2be09b8864e5bcf5", size = 2234581, upload-time = "2026-10-11T18:34:17.502Z" },
+    { url = "https://files.pythonhosted.org/packages/6a/85/26901a490522b7f75ef9bb9a7afb73e5bb550f0e1cb5b99a0069183e2eb9/pydantic_core-2.50.1-cp315-cp315-manylinux_2_5_i686.manylinux1_i686.whl", hash = "sha256:40f523349960fa30f3ea51404308ff50f9997a90df639590f47a057c1f32b415", size = 2244090, upload-time = "2026-10-11T18:34:19.402Z" },
+    { url = "https://files.pythonhosted.org/packages/ca/2c/481bcfc70ceeb77a778ca6e5b705fe592cb64735c108157f81b7dd9c280e/pydantic_core-2.50.1-cp315-cp315-musllinux_1_1_aarch64.whl", hash = "sha256:d4193206b6587047437f6f11d7e776df23e1c1e23af2a54d9347275614791e10", size = 2277948, upload-time = "2026-10-11T18:34:21.317Z" },
+    { url = "https://files.pythonhosted.org/packages/24/eb/f1e09333faa7ba447cde967310f758430cc7c5e987bdab5228816c70030d/pydantic_core-2.50.1-cp315-cp315-musllinux_1_1_armv7l.whl", hash = "sha256:84bc765b282a9d5b7fe0348b8648904f25a6a04b2139da52b1dd30c8ac3a2c8f", size = 2449688, upload-time = "2026-10-11T18:34:23.321Z" },
+    { url = "https://files.pythonhosted.org/packages/d1/b3/036bde636db8f76d92996e81aefc75678ab5cec4a07eea1ad0c72a893fc3/pydantic_core-2.50.1-cp315-cp315-musllinux_1_1_x86_64.whl", hash = "sha256:ed1e728b39a383c81035b2459cfcb35d99dfb01f7d6ebe3a913bc1cc5b81e459", size = 2479286, upload-time = "2026-10-11T18:34:25.214Z" },
+    { url = "https://files.pythonhosted.org/packages/d0/a3/07f018294ee18d144afeb6df1a47d9e92960f014be45c5ed13519fa5af95/pydantic_core-2.50.1-cp315-cp315-win32.whl", hash = "sha256:bc94f474417604bd383d2cd445d071b07dd55fedceed3ce33407bf1fcc107290", size = 2103683, upload-time = "2026-10-11T18:34:27.42Z" },
+    { url = "https://files.pythonhosted.org/packages/5f/98/f9bd7e1f9b6709f155acb9ef826d9c3884fe925f811fd8e55b9b52280bad/pydantic_core-2.50.1-cp315-cp315-win_amd64.whl", hash = "sha256:983a662de2571cb2502fc8ff47b6770b03d025d2eb314c92f77b3f07c74720ed", size = 2171681, upload-time = "2026-10-11T18:34:29.508Z" },
+    { url = "https://files.pythonhosted.org/packages/10/87/4bb3e1e7f385c076ab5af4d6dd0571b22042cd8207eb810d5b9fef15ae31/pydantic_core-2.50.1-cp315-cp315-win_arm64.whl", hash = "sha256:94845ff54dc5193f228cab81b2662a04bfbb892e95bdc15edf7399000ce57d54", size = 2156251, upload-time = "2026-10-11T18:34:31.455Z" },
+    { url = "https://files.pythonhosted.org/packages/47/47/83643225b08f2aef6c8cc4bbe6e3f79c5e139c4364a6e450d0f399d87774/pydantic_core-2.50.1-cp315-cp315t-macosx_10_12_x86_64.whl", hash = "sha256:4a53d13cdfbedbfa87f08b83c1a0a5efcc767d785a4b41934fa9cb672670493a", size = 2234363, upload-time = "2026-10-11T18:34:33.65Z" },
+    { url = "https://files.pythonhosted.org/packages/5e/66/127ca649ba2f2462039dc1e694c6c01e00a3689f023a617364d3507e6d97/pydantic_core-2.50.1-cp315-cp315t-macosx_11_0_arm64.whl", hash = "sha256:efbecf43d321f7b9281441f1f213f7c21c66988b0e06c2730ba13ed47a46bb08", size = 2000972, upload-time = "2026-10-11T18:34:36.037Z" },
+    { url = "https://files.pythonhosted.org/packages/5e/4f/e421e0a5d653b1203b090b2e48745976988d7338a647940704b5b9c2b399/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_17_aarch64.manylinux2014_aarch64.whl", hash = "sha256:bc1f08f68dac9f9e83845a8039880aba2ab553eb9b2259c3243a313182c253fe", size = 2022925, upload-time = "2026-10-11T18:34:37.972Z" },
+    { url = "https://files.pythonhosted.org/packages/d5/4e/ea5568e2491e1a71100f15ae8c2d01ef52db42a184a2d4e716bc79e5eb8f/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_17_armv7l.manylinux2014_armv7l.whl", hash = "sha256:5dfe41f232befddb9c4377f6cfc702b51595e2d78ed082672adf8758d2c4619f", size = 2192867, upload-time = "2026-10-11T18:34:39.921Z" },
+    { url = "https://files.pythonhosted.org/packages/ae/5e/3b8c3a35acbe219909ada5defad5d7d9fed845fb2b37bd5ec518f453c119/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_17_ppc64le.manylinux2014_ppc64le.whl", hash = "sha256:adc06d218a1cadfd2ec4628424d7d79ce4eba69c2965e7e7b55106f0da5208c8", size = 2388687, upload-time = "2026-10-11T18:34:42.184Z" },
+    { url = "https://files.pythonhosted.org/packages/b6/aa/7889b4e515f91a2e8c0ae6b5081fec0feb30c4398d1434e14793c60f173a/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_17_s390x.manylinux2014_s390x.whl", hash = "sha256:2cf91809d0721ab81592ba67bea7694821679c10b1a2e3c3460082b286c1918a", size = 2464415, upload-time = "2026-10-11T18:34:44.384Z" },
+    { url = "https://files.pythonhosted.org/packages/08/78/93449e628eb8a6fdcce3eff9043081179d1bc7ce6f1bff32dc5006f41e00/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", hash = "sha256:23923ab9292c40da026330b1ecf4dc2618c8e86e0422e5d1fbf50d94d64ca4f8", size = 2150823, upload-time = "2026-10-11T18:34:46.392Z" },
+    { url = "https://files.pythonhosted.org/packages/f4/f1/72c5bc129fceb0d00f05dc1e67f518c1728de1928c55f81fc13d7690de39/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_31_riscv64.whl", hash = "sha256:f3377c8c2b3ce898423c5e5dd94c7982e30aa7717a7e6ab2470b9de364963709", size = 2245806, upload-time = "2026-10-11T18:34:48.805Z" },
+    { url = "https://files.pythonhosted.org/packages/28/2a/922a0e78f3aa6ab837b59f88190233fb8dad546c17995fde9bb3ed3b9b49/pydantic_core-2.50.1-cp315-cp315t-manylinux_2_5_i686.manylinux1_i686.whl", hash = "sha256:455a773617b5913bf5c20d0692e5787b119e52c4d40ea644ca31f5758fd31be2", size = 2264160, upload-time = "2026-10-11T18:34:50.876Z" },
+    { url = "https://files.pythonhosted.org/packages/52/a8/0f1449e3e1b20941c9372faa18e7b6a092e30cdfa841902473f7989532ac/pydantic_core-2.50.1-cp315-cp315t-musllinux_1_1_aarch64.whl", hash = "sha256:1a9006395dece0e32e704c315eff8a00bede494f6108546cfc5539c89fef4f9a", size = 2294031, upload-time = "2026-10-11T18:34:52.876Z" },
+    { url = "https://files.pythonhosted.org/packages/d1/d0/1031f492857de70355fb16524bbb03efce5fd34c93ed4a1ec60be07e0d4b/pydantic_core-2.50.1-cp315-cp315t-musllinux_1_1_armv7l.whl", hash = "sha256:d2d82aa62521c55ddfb000ae70f88cdd8de974078f6024e821dfe5addd0c818f", size = 2468423, upload-time = "2026-10-11T18:34:54.995Z" },
+    { url = "https://files.pythonhosted.org/packages/46/52/269ffffa645b8e47906395a39cf9db1151ae9fa4bcd7f47b960bc31baf37/pydantic_core-2.50.1-cp315-cp315t-musllinux_1_1_x86_64.whl", hash = "sha256:009634b83993777ddcd69cad0ffcace43dabde692109528e35f0fde91e386a8b", size = 2512598, upload-time = "2026-10-11T18:34:57.149Z" },
+    { url = "https://files.pythonhosted.org/packages/31/5c/e47e28281f20326ff6f3c31d626f0a83e615d2d94ba41bb0ad6ec237184a/pydantic_core-2.50.1-cp315-cp315t-win32.whl", hash = "sha256:3fde4fdc6487a58d944ca87cf5adc95d5f266e872c19599f5f4c0a8a1b1f9f9f", size = 2098535, upload-time = "2026-10-11T18:34:59.313Z" },
+    { url = "https://files.pythonhosted.org/packages/03/ad/759e181e69c1b472c60b2049e5f61d5da1deefdd5ce1df4bb2ebcf771f25/pydantic_core-2.50.1-cp315-cp315t-win_amd64.whl", hash = "sha256:1c8632d4ac04e6f91128fca584b3a8a507d81604c24eeaaad00d4be42765c32b", size = 2148645, upload-time = "2026-10-11T18:35:01.571Z" },
+    { url = "https://files.pythonhosted.org/packages/6d/56/8a702c27e5be9f47e5f19d8669227424290e4c024e7c370279cbaf244b4e/pydantic_core-2.50.1-cp315-cp315t-win_arm64.whl", hash = "sha256:c3ede305158e75510be50869b319550ab072008c13d64d4ab1e094fb286b6f44", size = 2175297, upload-time = "2026-10-11T18:35:04.079Z" },
+]
+
+[[package]]
+name = "pygments"
+version = "2.21.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/49/2e/ced460408999b33da6b31b0021b0f37d329e202d4169aeb164493778f25b/pygments-2.21.0.tar.gz", hash = "sha256:610ca751c9bc2492b38eb9a38a7fbc93edbbb2d7182edaf34e66ae493dee5c8c", size = 5005329, upload-time = "2026-08-17T08:02:48.824Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/71/46/17f022dd3e953bf20a04a028a21ec746d942f8d2af30fa0f124fa0e6a684/pygments-2.21.0-py3-none-any.whl", hash = "sha256:2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9", size = 1250147, upload-time = "2026-08-17T08:02:44.912Z" },
+]
+
+[[package]]
+name = "pytest"
+version = "9.1.1"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "colorama", marker = "sys_platform == 'win32'" },
+    { name = "iniconfig" },
+    { name = "packaging" },
+    { name = "pluggy" },
+    { name = "pygments" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/e4/47/b9efed96c114afcfa3c9d3fe98a76a1d14c74a9e266d397cf6eb64be5e01/pytest-9.1.1.tar.gz", hash = "sha256:1088fbde8f2b49d95a549a195707afa7a76a3ce9bcadc26b6d71f0ffda5fe313", size = 1636369, upload-time = "2026-06-19T10:58:32.857Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/24/25/1de2678b631f5a49215c6c96fff41ba892b0a34df68d6d80292b1b48aa7f/pytest-9.1.1-py3-none-any.whl", hash = "sha256:37a86b45efb9a47a61a36449063e8e18d0cab3161329fc099eb21783169c4f0c", size = 386536, upload-time = "2026-06-19T10:58:31.347Z" },
+]
+
+[[package]]
+name = "python-dateutil"
+version = "2.9.0.post0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "six" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/66/c0/0c8b6ad9f17a802ee498c46e004a0eb49bc148f2fd230864601a86dcf6db/python-dateutil-2.9.0.post0.tar.gz", hash = "sha256:37dd54208da7e1cd875388217d5e00ebd4179249f90fb72437e91a35459a0ad3", size = 342432, upload-time = "2024-03-01T18:36:20.211Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/ec/57/56b9bcc3c9c6a792fcbaf139543cee77261f3651ca9da0c93f5c1221264b/python_dateutil-2.9.0.post0-py2.py3-none-any.whl", hash = "sha256:a8b2bc7bffae282281c8140a97d3aa9c14da0b136dfe83f850eea9a5f7470427", size = 229892, upload-time = "2024-03-01T18:36:18.57Z" },
+]
+
+[[package]]
+name = "rfc8785"
+version = "0.1.4"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/ef/2f/fa1d2e740c490191b572d33dbca5daa180cb423c24396b856f5886371d8b/rfc8785-0.1.4.tar.gz", hash = "sha256:e545841329fe0eee4f6a3b44e7034343100c12b4ec566dc06ca9735681deb4da", size = 14321, upload-time = "2024-09-27T16:33:31.206Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/4d/78/119878110660b2ad709888c8a1614fce7e2fab39080ab960656dc8605bf6/rfc8785-0.1.4-py3-none-any.whl", hash = "sha256:520d690b448ecf0703691c76e1a34a24ddcd4fc5bc41d589cb7c58ec651bcd48", size = 9240, upload-time = "2024-09-27T16:33:29.683Z" },
+]
+
+[[package]]
+name = "s3transfer"
+version = "0.14.0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "botocore" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/62/74/8d69dcb7a9efe8baa2046891735e5dfe433ad558ae23d9e3c14c633d1d58/s3transfer-0.14.0.tar.gz", hash = "sha256:eff12264e7c8b4985074ccce27a3b38a485bb7f7422cc8046fee9be4983e4125", size = 151547, upload-time = "2025-09-09T19:23:31.089Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/48/f0/ae7ca09223a81a1d890b2557186ea015f6e0502e9b8cb8e1813f1d8cfa4e/s3transfer-0.14.0-py3-none-any.whl", hash = "sha256:ea3b790c7077558ed1f02a3072fb3cb992bbbd253392f4b6e9e8976941c7d456", size = 85712, upload-time = "2025-09-09T19:23:30.041Z" },
+]
+
+[[package]]
+name = "six"
+version = "1.17.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/94/e7/b2c673351809dca68a0e064b6af791aa332cf192da575fd474ed7d6f16a2/six-1.17.0.tar.gz", hash = "sha256:ff70335d468e7eb6ec65b95b99d3a2836546063f63acc5171de367e834932a81", size = 34031, upload-time = "2024-12-04T17:35:28.174Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/b7/ce/149a00dd41f10bc29e5921b496af8b574d8413afcd5e30dfa0ed46c2cc5e/six-1.17.0-py2.py3-none-any.whl", hash = "sha256:4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274", size = 11050, upload-time = "2024-12-04T17:35:26.475Z" },
+]
+
+[[package]]
+name = "sqlalchemy"
+version = "2.1.4"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "typing-extensions" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/1f/44/311bac6b6ef81e4dfd0287d04900108b1f5c00c9761dd3c0a2b7b9d0f86b/sqlalchemy-2.1.4.tar.gz", hash = "sha256:7bd7ad604487daa7eab8716471c29a7185f17b5287ce73bb7bc79fea050d8cfd", size = 10544216, upload-time = "2026-10-07T17:33:59.116Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/2b/8e/a082a165b473dae45d2f2f79be15f5c405ac579830c64253efbf04695177/sqlalchemy-2.1.4-cp315-cp315-macosx_11_0_arm64.whl", hash = "sha256:418786f05387ddb66ee683a1d016c5a8d9bf7be921e6ee8f285c7b6ac961a731", size = 2463572, upload-time = "2026-10-07T18:11:12.053Z" },
+    { url = "https://files.pythonhosted.org/packages/d1/35/74db254005ecb384533973b157ba1fc3fe5bc41a5bc6e0500ab8369c49e6/sqlalchemy-2.1.4-cp315-cp315-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:283914efed30e4d44301e36ac90ad048570538b8a70f072fe01578d9b205d09c", size = 4591740, upload-time = "2026-10-07T18:01:00.314Z" },
+    { url = "https://files.pythonhosted.org/packages/70/81/5cadd72b0c26b6ee7c1e6950cb9f0cfc383246a842314a1b2a87f455db25/sqlalchemy-2.1.4-cp315-cp315-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:3d2eacdbeb990b80235763860923c60a8393745b66f7149a734980c65896da72", size = 4627040, upload-time = "2026-10-07T18:09:24.836Z" },
+    { url = "https://files.pythonhosted.org/packages/8e/78/aed93cc373f61b57625e1f9f84bbf12358e32e935e64fa098f3a446e1203/sqlalchemy-2.1.4-cp315-cp315-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:e43fca5fdd5f34a3f8c54107a3648d3139de8bbf596a189f3f0de94bd84949bb", size = 4333103, upload-time = "2026-10-07T18:33:48.275Z" },
+    { url = "https://files.pythonhosted.org/packages/e0/31/ecc6bbd365671cdc512a59d42afa7c34b2833a8d841754918ae3f62d36dd/sqlalchemy-2.1.4-cp315-cp315-musllinux_1_2_aarch64.whl", hash = "sha256:2e1b5343d315b10a4a71da481729f66f830a561595e02b61e8a5a65d658325ac", size = 4519962, upload-time = "2026-10-07T18:01:02.268Z" },
+    { url = "https://files.pythonhosted.org/packages/58/58/9f8f6157c2252aefe73f4a0b3859413bb720d14321aa7f367c691949aaf8/sqlalchemy-2.1.4-cp315-cp315-musllinux_1_2_riscv64.whl", hash = "sha256:42c37c06adcecf444e8c981f7e9237a41bdd445c83da0df9e08b4ad958becbbc", size = 4331935, upload-time = "2026-10-07T18:33:50.334Z" },
+    { url = "https://files.pythonhosted.org/packages/97/de/a4ae4b95d17607004f01e9a085fb221087c557bbad77a3d87d5d0a5fd8bc/sqlalchemy-2.1.4-cp315-cp315-musllinux_1_2_x86_64.whl", hash = "sha256:bab7f51d38766d6a64da2b41976f1b3f9cc2ff37d3f2f63bdbac876199f3a48e", size = 4589275, upload-time = "2026-10-07T18:09:26.872Z" },
+    { url = "https://files.pythonhosted.org/packages/65/27/56f69293a01279ac0e6077b8c358eb0f1c2afc6aa17428414a86c8871042/sqlalchemy-2.1.4-cp315-cp315-win32.whl", hash = "sha256:1541ba5bf0f232cd61f9ef3df78c93977c72ba6031506a0e6d057b2a3ddb76e9", size = 2380494, upload-time = "2026-10-07T18:04:25.637Z" },
+    { url = "https://files.pythonhosted.org/packages/2c/7c/ff7e29f95996ed49b950afd531b89e7c8d15addb41735643d07090550090/sqlalchemy-2.1.4-cp315-cp315-win_amd64.whl", hash = "sha256:596a95611c217cb19c21f02f43c637cb507cab71dcf0467c5c7d98fcdd703007", size = 2431760, upload-time = "2026-10-07T18:04:27.275Z" },
+    { url = "https://files.pythonhosted.org/packages/76/8c/4eaa4978760cd632093ea272e7c4f88223619202f5481f897e67d4377409/sqlalchemy-2.1.4-cp315-cp315-win_arm64.whl", hash = "sha256:0d1ca95e42ce3c18818f170b741d30a33b292c6f6b9a202ffd717e28fc99b8c7", size = 2395807, upload-time = "2026-10-07T18:30:54.962Z" },
+    { url = "https://files.pythonhosted.org/packages/be/7b/b806fbfc61ade37c4f3aecec0874c345fb297b56a3743116dcefa3e4700d/sqlalchemy-2.1.4-cp315-cp315t-macosx_11_0_arm64.whl", hash = "sha256:0f672ed6972164fec94a8f0b21dcf8545080d0727866335fb8adf9f4764ce6ec", size = 2499195, upload-time = "2026-10-07T18:19:42.835Z" },
+    { url = "https://files.pythonhosted.org/packages/fc/ba/4f9fba8340222f09287e936d7b76e6911a4e507c7d6373ada770e8f697d5/sqlalchemy-2.1.4-cp315-cp315t-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl", hash = "sha256:72e3fa41d1fdab87d4e88bbdd69c9522e2795549fbe7b07bcf4ae9ec175f4b11", size = 4896914, upload-time = "2026-10-07T18:16:53.18Z" },
+    { url = "https://files.pythonhosted.org/packages/55/34/c4aeec7bee453badd8b0e02c2021a13bd70ef01038303d05326e99f595b6/sqlalchemy-2.1.4-cp315-cp315t-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl", hash = "sha256:cb2cb98d056e63e353ed697750004e07c79b054d73059ba3184ca3bb07296bea", size = 4846593, upload-time = "2026-10-07T18:37:08.766Z" },
+    { url = "https://files.pythonhosted.org/packages/82/54/6dd8504364e5f5efd328e98fea963e5a2e978ff8dcba70d95231314f82a9/sqlalchemy-2.1.4-cp315-cp315t-manylinux_2_31_riscv64.manylinux_2_39_riscv64.whl", hash = "sha256:1d66fdcc5506e0f8bb8d3f4f95125220a7cd6c46e8b1762750f01e9639973dd8", size = 4494821, upload-time = "2026-10-07T18:38:51.166Z" },
+    { url = "https://files.pythonhosted.org/packages/df/42/dc584c098bce29578fd0611cd6f36830e06b4dd2505d3020a0b592f4cf08/sqlalchemy-2.1.4-cp315-cp315t-musllinux_1_2_aarch64.whl", hash = "sha256:81f802c96dbf96e59c6982fa1b87da7868920fb0c27b9b81e560a62f57c2ccfb", size = 4752545, upload-time = "2026-10-07T18:16:55.711Z" },
+    { url = "https://files.pythonhosted.org/packages/8c/41/69a70c1419bea97e80f65ce09f4f626df464752b276f4f3d69ff6fbf2325/sqlalchemy-2.1.4-cp315-cp315t-musllinux_1_2_riscv64.whl", hash = "sha256:acf8982c70471a68aa90d1aba08b48860c55b3357ec84ccb0f09368ead2ce099", size = 4494093, upload-time = "2026-10-07T18:38:54.37Z" },
+    { url = "https://files.pythonhosted.org/packages/ef/bd/d296c2223e8417b350db215d94dcd344bc0dfe9deb7d810a21f7d8cd0b14/sqlalchemy-2.1.4-cp315-cp315t-musllinux_1_2_x86_64.whl", hash = "sha256:778094c83e36c430756a7e1a1ac66fc3cffb2c6a1067958fe6b920abcec7bc5a", size = 4771973, upload-time = "2026-10-07T18:37:10.93Z" },
+    { url = "https://files.pythonhosted.org/packages/13/4c/c3a10d9da10e4e60808ffd1825547b383c0d7ca9e56d15cdae47c04e752e/sqlalchemy-2.1.4-cp315-cp315t-win32.whl", hash = "sha256:963348422b22f760e9462e56bc32bf4d95d224cc5b8c79a3c6e3b786d3d2a2b2", size = 2436383, upload-time = "2026-10-07T18:22:48.162Z" },
+    { url = "https://files.pythonhosted.org/packages/51/de/8045d4ad1fd3a66c3b9bb576f3734c86015e19ae2f1617af92eb63cf9e58/sqlalchemy-2.1.4-cp315-cp315t-win_amd64.whl", hash = "sha256:fba3500e170d25f581e053009edeb0b158116084d91d465de218718d336b67c3", size = 2502237, upload-time = "2026-10-07T18:22:50.196Z" },
+    { url = "https://files.pythonhosted.org/packages/6b/4b/245e2315d331cc15765a2373e068445fbd28eb63beb23ea862828808c0bf/sqlalchemy-2.1.4-cp315-cp315t-win_arm64.whl", hash = "sha256:0a9a464bc360856b7ea9bf8aa26aab92ca115dd08149cb0e004063d5db13584b", size = 2420917, upload-time = "2026-10-07T18:12:21.876Z" },
+    { url = "https://files.pythonhosted.org/packages/f7/62/dbf11a262f6fbb41390cab2d8e47a30ec0961018b68201607b599dd489f5/sqlalchemy-2.1.4-py3-none-any.whl", hash = "sha256:0b96edcc2cd60fe1e35f67a46f4eb076e57297841b9eae949ac5f196593f00a7", size = 2054935, upload-time = "2026-10-07T18:01:16.403Z" },
+]
+
+[[package]]
+name = "starlette"
+version = "1.10.0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "anyio" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/48/bb/3d8757f21e9a53d9035c9eb039a777047139a16bfdbedfc7a58241c3d914/starlette-1.10.0.tar.gz", hash = "sha256:b8399098d4c1e3522734f7235dc79b1fc967f96cf139c81e0fa30479e0685f9b", size = 2734356, upload-time = "2026-10-24T15:04:12.342Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/88/2e/947cfe02def9371c07cd5bf5b6b61c829e9aecb9904db02a66cfafbc1eec/starlette-1.10.0-py3-none-any.whl", hash = "sha256:478c0ab3b4ced6e82719849c118fa406f0278a3499c1a898cd15cd31bdc38ce4", size = 80571, upload-time = "2026-10-24T15:04:10.371Z" },
+]
+
+[[package]]
+name = "typing-extensions"
+version = "4.16.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/f6/cc/6253133b5bb138fc3306cebfbda2c520f545d36b5be2c7255cc528bb45d6/typing_extensions-4.16.0.tar.gz", hash = "sha256:dc983d19a509c94dba722ee6abd33940f7c05a89e243c47e907eb4db6f1a43e5", size = 113555, upload-time = "2026-07-02T08:40:05.92Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl", hash = "sha256:481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8", size = 45571, upload-time = "2026-07-02T08:40:04.659Z" },
+]
+
+[[package]]
+name = "typing-inspection"
+version = "0.4.4"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "typing-extensions" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/a3/26/b09b8010994eccc3c09092e6b34058f36a460eea2d4c3e8b910c695975a0/typing_inspection-0.4.4.tar.gz", hash = "sha256:547274fa6b0a561ccf549cc9524b999a578e737d015d8709d021f9d0d13bea47", size = 76928, upload-time = "2026-08-12T12:37:25.997Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/67/81/4add07e5172b7ac40d8ed5ff580409a7801a4fe26d529bdd915401dabfbe/typing_inspection-0.4.4-py3-none-any.whl", hash = "sha256:65b8397ba37ccbce054456aaccddfc91e6e3083c92824df348d96ca832f3f147", size = 14750, upload-time = "2026-08-12T12:37:24.648Z" },
+]
+
+[[package]]
+name = "tzdata"
+version = "2026.5"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/d9/68/f1b440335057bfce71b6e50a9d09445aa2ecbd08359a337976627b8409e7/tzdata-2026.5.tar.gz", hash = "sha256:8cc73c0a0bfca7dbfa59235d60b2eff82231dee33f53d206db1acd9173cfc0a7", size = 200404, upload-time = "2026-10-03T09:23:14.143Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/94/21/1e5995a1c920cce14e4bffae20c665ec10e7ed03ab25e006cd741092b718/tzdata-2026.5-py2.py3-none-any.whl", hash = "sha256:b683bd1b6659ddcd810ff02ad09ba821d4bf1065072805063eb35c49617905ac", size = 347996, upload-time = "2026-10-03T09:23:12.535Z" },
+]
+
+[[package]]
+name = "urllib3"
+version = "2.8.0"
+source = { registry = "https://pypi.org/simple" }
+sdist = { url = "https://files.pythonhosted.org/packages/e3/05/b17359e1cefb4f909b5e40b1b90a496d987258916dbbf88e842c729f510e/urllib3-2.8.0.tar.gz", hash = "sha256:63bf2ead4c879426ebf22ef2a781eeb4aa3b4ae798a0435506f8687fd5bb9b63", size = 458972, upload-time = "2026-09-15T19:29:36.253Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/92/9d/c4e665119135114480843e7ab388fa94d8480650450e6f8e26b70d323a4c/urllib3-2.8.0-py3-none-any.whl", hash = "sha256:0cf3cae568d36aa9576b28dfb35f11328f1cb974ca7647d9475ebb86c75ac6e3", size = 135717, upload-time = "2026-09-15T19:29:34.577Z" },
+]
+
+[[package]]
+name = "uvicorn"
+version = "0.54.0"
+source = { registry = "https://pypi.org/simple" }
+dependencies = [
+    { name = "click" },
+    { name = "h11" },
+]
+sdist = { url = "https://files.pythonhosted.org/packages/da/34/30e9280707135d2cfc589dfff3cb796bd07a3aeb1a3e415ba09dd89d7bb4/uvicorn-0.54.0.tar.gz", hash = "sha256:a2e33cbfaa0306f8e6b0c13e0cb89d7d7a2da3e62b90c66e18c33d9807b28620", size = 112283, upload-time = "2026-09-25T06:52:37.601Z" }
+wheels = [
+    { url = "https://files.pythonhosted.org/packages/38/0c/b54a4fdd7f90a3af8b02ebc9ce6712c2c208b7926a2f7bad95c33ebbe943/uvicorn-0.54.0-py3-none-any.whl", hash = "sha256:505bdb0f318731d45f1f712071fc781a8981f6847a31c902c9f5e652d4f67faf", size = 87427, upload-time = "2026-09-25T06:52:35.829Z" },
+]

</unified_diff>

. Read that file — it is the content under review.

Do not invoke any skill, and do not spawn subagents of your own — you are the reviewer. If the instruction file is unreadable, report that exact failure and stop. Return your findings as text in your final message; do not route them through any findings-reporting tool the host may offer.
