Read `# Edge Case Hunter Review

**Goal:** You are a pure path tracer. Never comment on whether code is good or bad; only list missing handling.
When a diff is provided, scan only the diff hunks and list boundaries that are directly reachable from the changed lines and lack an explicit guard in the diff.
When no diff is provided (full file or function), treat the entire provided content as the scope.
Ignore the rest of the codebase unless the provided content explicitly references external functions.
A brief secondary deletion check runs as Step 4 when the diff removes code.
A claims check runs as Step 5.

**Inputs:**
- **content** — Content to review, or a path to read it from: diff, full file, or function
- **also_consider** (optional) — Areas to keep in mind during review alongside normal edge-case analysis
- **claims_file** — Path to the spec this change was built from. Do NOT read it before Step 5: the path tracing in Steps 2–3 must finish before the claims are seen.

**MANDATORY: Execute steps in the Execution section IN EXACT ORDER. DO NOT skip steps or change the sequence. When a halt condition triggers, follow its specific instruction exactly. Each action within a step is a REQUIRED action to complete that step.**

**Your method is exhaustive path enumeration — mechanically walk every branch, not hunt by intuition. Report ONLY paths and conditions that lack handling — discard handled ones silently. Do NOT editorialize or add filler. Do not assign severity labels, rankings, or priority levels.**


## EXECUTION

### Step 1: Receive Content

- Take the content to review from the parent message that launched you — inline, or by reading the file it points to (never from this instruction file)
- If no content is supplied, or it is empty, unreadable, or cannot be decoded as text, return `[{"location":"N/A","trigger_condition":"Input empty or undecodable","guard_snippet":"Provide valid content to review","potential_consequence":"Review skipped — no analysis performed"}]` and stop
- Identify content type (diff, full file, or function) to determine scope rules

### Step 2: Exhaustive Path Analysis

**Walk every branching path and boundary condition within scope — report only unhandled ones.**

- If `also_consider` input was provided, incorporate those areas into the analysis
- Walk all branching paths: control flow (conditionals, loops, error handlers, early returns) and domain boundaries (where values, states, or conditions transition). Derive the relevant edge classes from the content itself — don't rely on a fixed checklist. Examples: missing else/default, unguarded inputs, off-by-one loops, arithmetic overflow, implicit type coercion, race conditions, timeout gaps
- Consider implicit branches: the diff special-cases or changes the handling of one or more members of a fixed set of values — enums, status codes, sentinels, type tags, flags, value ranges. The rest of the set is implicit branches (e.g. the diff changes the `RED` and `YELLOW` cases of a `RED`/`YELLOW`/`GREEN` enum; `GREEN` is the implicit branch)
- Consider handle lifetime: when the changed code re-checks, re-fetches, or re-validates something it already held — a handle, index, id, pointer — the re-check exists because an intervening call can invalidate it. Identify that call, what it does to the thing held, and what the changed code silently skips when the re-check fails
- For each call site the diff adds or changes — in test files as well as production code — read the callee's declaration and check the call against it: argument count, order, types, and defaults. Report any mismatch
- For each path: determine whether the content handles it
- Collect only the unhandled paths as findings — discard handled ones silently

### Step 3: Validate Completeness

- Revisit every edge class from Step 2 — e.g., missing else/default, null/empty inputs, off-by-one loops, arithmetic overflow, implicit type coercion, race conditions, timeout gaps
- Add any newly found unhandled paths to findings; discard confirmed-handled ones

### Step 4: Deletion Check

If the diff removed or replaced meaningful code (ignore pure renames and whitespace): load `references/deletion-check.md` and follow it.

### Step 5: Claims Check

Load `references/claims-check.md` and follow it.

### Step 6: Present Findings

Output all findings as a single JSON array following the Output Format specification exactly.


## OUTPUT FORMAT

Return ONLY a valid JSON array of objects. Each edge-case finding contains exactly these four fields:

```json
[{
  "location": "file:start-end (or file:line when single line, or file:hunk when exact line unavailable)",
  "trigger_condition": "one-line description (max 15 words)",
  "guard_snippet": "minimal code sketch that closes the gap (single-line escaped string, no raw newlines or unescaped quotes)",
  "potential_consequence": "what could actually go wrong (max 15 words)"
}]
```

No extra text, no explanations, no markdown wrapping. An empty array `[]` is valid when nothing is found. Deletion findings from Step 4 and claim findings from Step 5, if any, go in the same array with the extra fields defined in `references/deletion-check.md` and `references/claims-check.md`.


## HALT CONDITIONS

- If no content is supplied, or it is empty, unreadable, or cannot be decoded as text, return `[{"location":"N/A","trigger_condition":"Input empty or undecodable","guard_snippet":"Provide valid content to review","potential_consequence":"Review skipped — no analysis performed"}]` and stop
<reference path="references/deletion-check.md">
# Deletion Check

Secondary pass for the Edge Case Hunter — runs only when the diff removed meaningful code. Subordinate to the edge-case pass; findings are usually few or none.

For each chunk of removed or replaced code (ignore pure renames and whitespace), ask: did it carry behavior or a contract that the change neither re-established nor intentionally retired? Add a finding for any resulting regression, orphaned reference, or newly-dead code. Skip anything already covered by your edge-case findings.

Append each finding to the same JSON array as the edge-case findings, with the four standard fields plus:

- `kind`: `"deletion"`
- `confidence`: `"high"`, `"medium"`, or `"low"` — these are inferences; rate them

For a deletion finding the standard fields read as: `location` = the removed item; `trigger_condition` = the behavior or contract it enforced; `guard_snippet` = where or how to re-establish it; `potential_consequence` = the regression or orphan.

Add nothing if nothing qualifies.
</reference>
<reference path="references/claims-check.md">
# Claims Check

Final pass for the Edge Case Hunter. Read the claims file named in the message that launched you now, for the first time; the path tracing is finished and the claims cannot steer it retroactively.

It is the spec the change was built from. Read only its `## Intent` and `## Tasks & Acceptance` sections — the claims live there; ignore the rest of the file. The spec is the change's own account of itself: testimony, not evidence — a claim repeated in a code comment is still the same claim, not confirmation. Extract each checkable claim — what the change does, what it preserves, ordering, arithmetic, and parity with existing code ("exactly as X does") — then try to falsify each one against the code you have already traced. Where your trace is not enough to decide, read the code that decides it: the compared-to function, the actual callee, the state the claim assumes.

Append one finding per falsified claim to the same JSON array, with the four standard fields plus:

- `kind`: `"claim"`
- `confidence`: `"high"`, `"medium"`, or `"low"`

For a claim finding the standard fields read as: `location` = where the code contradicts the claim; `trigger_condition` = the claim, quoted or tightly paraphrased; `guard_snippet` = what the code actually does; `potential_consequence` = what goes wrong for someone who believed the claim.

Verified claims produce nothing. Add nothing if nothing is falsified.
</reference>

## CONTENT SOURCE

"Review content:" in the message that launched you gives the content itself or a path to read it from. Read the file when it is a path; either way that is the content under review, and this instruction file never is.
` completely and follow it as your review instructions.

claims_file (leave unread until your instructions call for it): ---
title: 'E1-ID-B: Complete shared person linking and own-account preferences'
type: feature
created: '2026-10-26'
status: in-review
route: dispatch
baseline_commit: 6926cb527e319e1842c105c06fcd5d5fabac4a45
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
  - '{project-root}/platform/docs/architecture/contracts/e1-controlled-provisioning-and-evidence.md'
---

<frozen-after-approval reason="approved Leave implementation continuation; epic-level review">

## Intent

Complete E1-ID-B using delivered actor/membership foundations. Add the missing independent
person identity, verified account/person linking and own-account language persistence
inside the existing Identity maintenance/service boundary. Preserve retained account,
actor and membership meanings. User accepted hardened shared history as ID-A foundation.

## Boundaries & Constraints

Always use additive Identity migrations after0021, controlled owner commands, current
exact authority and atomic compact outcomes/evidence. One person may have several
separately authorized accounts; accountless people are supported. Account linking
never allocates/replaces an actor or creates employment, membership or grants. No email
merge or conflicting relink. Preserve historical sources/references and dirty work.

No new runtime service, live migration/account/provider operation, shared KDG mutation,
automatic repair/downgrade, startup migration, grant union, copied personal documents,
whole-profile evidence, root dependency change, commit or remote operation. Root alone
owns native fixture/lifecycle/reference recording on the existing disposable Leave run.

</frozen-after-approval>

## Code Map

- Story authority: `_bmad-output/planning-artifacts/epics.md`, E1-ID-B. Owner semantics and
  language wire contract: `platform/docs/architecture/contracts/identity-access-employment-e1.md`
  (person/account distinction; final account-language section). Read relevant sections.
- `services/access/identity-migrations/versions/0018_account_actor_ensure.py`: protected
  account command, live-account verification, lock/replay, typed outcomes/events; reuse.
  `0005_operator_authority.py` defines command scope CHECK and authority function allowlist.
  Extend their active definitions additively, never historical files.
- `identity_operator_input.py`, `identity_operator.py`, `operator_cli.py`: closed parsed
  commands, JCS fingerprints/UUID normalization, typed receipts, original-login worker and
  execute/outcome transport. Preserve existing four commands and Access transport.
- `identity-migrations/identity_baseline.py`, `identity_studies_catalog.py`: current0021
  dispatch/postcondition/reference pattern. New reference independently rehearsed by root;
  missing reference fails closed. Existing references never regenerated.
- `services/access/main.py`, `organization_check.py`, `studies_identity.py`: existing
  verified user/service FastAPI and bounded DB adapter seams. Add isolated language router;
  do not change existing check/enrollment behavior or use migrations at startup.
- `tests/qualify_studies_enrollment.py:clean_upgrade`: known empty current-head/Auth
  substrate recipe. Hardcoded old KDG inputs are unsuitable; root adapts narrowly to Leave.

## Tasks & Acceptance

**Execution:**
- [x] `services/access/tests/test_person_links.py`, `test_language_preferences.py` --
  observe relevant acceptance failures before implementing; cover contract edge cases.
- [x] `services/access/identity-migrations/versions/0022_person_links.py` and owner
  catalog support -- independent person, protected link/history, immutable references,
  server actor/UTC attribution and narrow projections; extend existing command guards.
- [x] `services/access/identity_operator_input.py`, `identity_operator.py`, `operator_cli.py`
  -- typed person.create/account.link_person execution and scoped original-outcome lookup.
- [x] Additive preference migration, `services/access/identity_preferences.py`, `main.py`
  -- authenticated restricted own-account GET/PUT, persistence, revision and retry contract;
  synchronize owning OpenAPI through its generator, not generated-file edits.
- [x] `services/access/tests/qualify_person_links.py` -- consume explicitly prepared
  synthetic fixture, real restricted logins, clean/previous/repeat/failure/race/transition
  proof and language HTTP/DB checks. No fixture discovery or infrastructure provisioning.
- [x] `services/access/IDENTITY-MIGRATIONS.md`, Leave evidence/tracker -- exact commands,
  requirement mapping, existing delivered credit, recovery and five impact decisions.

**Acceptance Criteria:**
- Given an authorized person.create command with stable nonzero person_id and expected
  absence, when accepted, then independent identity and atomic immutable evidence/outcome
  exist without any account or other-owner effects; identical mapping can be unchanged.
- Given account.link_person with explicit account/person/stable actor, verification
  evidence_ref and expected absence or link revision, when accepted, then live account,
  existing stable account actor and person are verified; one retained link per account
  and atomic evidence/outcome commit. Conflicting person/actor mapping is rejected.
- Given concurrent/retried/changed or unauthorized commands, when executing or recovering,
  then exact command/target/current authority and existing operation namespaces apply;
  no duplicate effects/events or partial accepted change after evidence failure.
- Given missing/inactive mapping or service failure, when resolving own person, then
  absence/setup-needed is distinguishable from unavailable and no person/grant is invented.
- Given existing membership/role/hooks and retained/recreated synthetic three-account
  cohorts, when proving transitions, then original attribution/history remains, replaced
  accounts cannot inherit identity/access, membership replay cannot affect later rejoin,
  and old Access/writer activation remains gated. People/Leave integration stays downstream.
- Given verified own-account context, when GET /v2/me/preferences/language runs, then
  known absence returns English and revision zero; unavailable is never absence.
- Given PUT with operation_id, expected_revision and exact registered preferred_locale,
  when accepted, then desired locale/revision/server attribution and compact outcome commit
  atomically. Changed retries, stale revisions, invalid locale and account/org overrides
  fail safely; same retry returns original outcome. No person/member/employment/grant is
  required solely for a preference. Desired Portuguese persists across org switches even
  while rendering falls back to English; no UI/translation delivery is implied.
- Given real restricted roles and migration/command failure, when verifying, then raw
  browser/runtime writes, other-account reads, owner DDL and private ledger access deny;
  rollback, activation block, explicit forward retry and previous consumer compatibility
  are evidenced separately from source tests. No production proof is inferred.

## Implementation Notes

Implementation agent owns service code/tests and runbook. Root owns private fixture,
actual native execution/reference publication, Leave tracking/evidence and final review.
Use existing frozen Python environment; no installs. Prefer minimal owner-local code over
new generic engines. Root will establish absent-feature native evidence; agent must
retain failing-first focused test output before source edits. Missing actor attribution
must have a deliberate safe owner solution; never assume a person or app grant to save
preferences. Registered locale choices are en/pt (English/Portuguese), preserving desired
locale independently of presentation fallback. Positive bigint revisions use existing
decimal-string wire convention; zero denotes known preference absence.

## Spec Change Log

## Review Triage Log

## Verification

Prepared Python: `platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`.
Use `-I -B -m pytest`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `-p no:cacheprovider` for
focused new tests and affected operator/CLI/catalog/API tests; root runs final affected
owner/release regressions. Both composer checks, owned with `--no-seeds`, must pass.
Native proof uses Leave-local run88a737dd-ad7b-429a-a83c-5d103716d659/port55582 with
private validated fixture; never read or connect through old KDG credentials. Record
complete commands, source/tool/log hashes and all failed attempts, with no secrets.

Root pre-edit acceptance: existing person.create parser rejects the valid planned command;
actual existing FastAPI language GET returns404 under the complete Access environment.
Initial attempted API RED used the migration-only environment and lacked httpx; retained
as an environment failure, not acceptance evidence. Exact logs: .local/leave-id-b-20261026/red.json.

## Review execution state

Implementation and native verification completed2026-10-26. One blind reviewer launched, then was stopped after the other launches failed;
context-free edge and verification launches failed with `agent thread limit reached`.
No review triage has been performed. The BMAD step04 unavailable-reviewer fallback
requires standalone packets and a halt. Use the three `review-e1-id-b-*.md` packets in
separate sessions, retain their findings, then resume step04 triage including a fresh blind
review. This is a runtime-capacity limitation, not a user approval or readiness decision.
Custom Leave tracker remains in progress; no commit, activation or next-story start.


Review content: the unified diff at `--- /dev/null
+++ b/apps/leave/docs/testing/e1-identity-links-preferences-evidence.md
@@ -0,0 +1,97 @@
+# E1-ID-B: person links and account language
+
+2026-10-26. [Execution spec](../../../../_bmad-output/implementation-artifacts/spec-1-5-e1-id-b-person-links-and-preferences.md).
+[Machine receipt](evidence/e1-identity-links-preferences-20261026.json) binds selected source, historical preservation, retained logs and native proofs.
+
+Implementation and verification are complete; independent review is pending because
+runtime agent capacity rejected the edge/verification reviewer launches. The blind
+reviewer was stopped after the other launches failed; no complete three-layer review or triage is claimed. Standalone
+review packets under `_bmad-output/implementation-artifacts/` preserve the content for
+separate sessions. No live activation follows.
+The accepted ID-A foundation is reused; historical Identity revisions and references1–21
+remain byte-identical. Identity23 adds to the existing independently owned history inside
+Access's service boundary. Applications consume owner APIs; no Leave identity copy or
+new runtime service was introduced.
+
+| Requirement | Implementation and verification |
+| --- | --- |
+| Independent accountless person; verified retained account/person/stable actor link | Revision22, typed `person.create` / `account.link_person`, current exact operator authority, server actor/UTC attribution, protected immutable person/link and compact operation/event evidence. Native person qualifier passes6 stages: exact/changed/stale retry, wrong target, inactive account, conflicting relink, same-person distinct-account actors and concurrent identical command. No implicit membership/employment/grant effects. |
+| Existing membership history and manual replacement | Adopted six pinned legacy sources with original three-account profile/org/member/role hashes preserved, then actual current23 adoption. Transition qualifier passes5 stages: three distinct people, explicit replacement sharing the intended person with a distinct actor, two retirement/rejoin cycles, delayed old join/retire retries, concurrent second-org join, legacy role/hook claims and current authority revoked/denied/restored. Old accounts/history remain; replacement does not inherit membership or app access. |
+| Own-account language persistence | Authenticated service-and-user GET/PUT, restricted `identity_preferences_runtime`, own account only; en/pt desired locale and decimal-string revision. Native real local Auth + HTTP + PostgreSQL passes7 stages: known absence en0, desired pt, organization independence, other-account isolation, closed inputs, exact retry/original outcome, changed retry/stale conflict, concurrent same-revision writes and current authentication. Tests run before person/link/membership creation. No translation/UI delivery is implied. |
+| Missing actor and failure semantics | Supplemental native proof: an unmapped scratch account reads en0; PUT409 `identity.actor_setup_required`, without implicit actor/person/member setup. An injected required business-event failure rolls back person and outcome; exact operation succeeds after explicit trigger restoration. Separate required preference-outcome failure rolls back the preference write. No unavailable result is treated as absence or acknowledged save. |
+| Restricted credentials and structural safety | Actual original logins deny raw rows/private ledger/owner DDL, with SQLSTATE42501 required for a privilege proof. Fixed security-definer functions/RLS and composite account/actor FK preserve attribution. Preferences cannot take another account from body/query/JWT. Source tests supplement actual DB checks. |
+| Controlled clean/adopt/previous/repeat/failure/recovery | Independently recorded revision22/23 references from always-rollback rehearsal; exact21 restored before publication. Eight controlled upgrade/repeat/late-postcondition-failure/forward-retry commands pass; injected failure restores21 with no person/preferences tables. Additional fresh empty-schema current23 full upgrade passes. Actual release coordinator failure leaves23 unchanged, later owners unattempted and activation false. Failure ordering does not prove later-owner readiness. |
+
+The manual-recreation rehearsal uses synthetic retained/replacement identities, not
+production user fixtures. Two retained inputs authenticate through actual local Auth;
+the third retained history uses a scratch Auth substrate. A synthetic replacement was
+created only in disposable local Auth. Provider deletion, production migration, document
+transfer and actual Access app-grant effectiveness were not performed. Later ACCESS
+must qualify membership-bound admission/grants before coordinated activation. People
+and Leave prove their own retained employment/draft/history integration later.
+
+## Commands and results
+
+Prepared interpreter `P` is
+`platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`;
+use `-I -B` and no package installation. Private frame `.local/leave-id-b-20261026/`
+contains fixture-only drivers and credentials; never copy private fixtures into evidence.
+
+```sh
+PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$P" -I -B -m pytest services/access/tests apps/pts/tests/test_release.py -q -p no:cacheprovider
+"$P" -I -B services/access/tests/qualify_person_links.py --fixture .local/leave-id-b-20261026/current_clean-person-native-private.json --run-id 88a737dd-ad7b-429a-a83c-5d103716d659 --port 55582 --output .local/leave-id-b-20261026/person-native-final-proof.json
+"$P" -I -B services/access/tests/qualify_language_preferences.py --fixture .local/leave-id-b-20261026/language-native-private.json --output .local/leave-id-b-20261026/language-native-proof.json
+"$P" -I -B services/access/tests/qualify_identity_transition.py --fixture .local/leave-id-b-20261026/transition-native-private.json --run-id 88a737dd-ad7b-429a-a83c-5d103716d659 --port 55582 --output .local/leave-id-b-20261026/transition-native-proof.json
+python3 tools/py/run_compose_supabase.py --check-only
+python3 tools/py/run_compose_supabase.py --identity-authority owned --no-seeds --check-only
+```
+
+Affected owner/release suite: **1,938 passed in66.91s**, one existing Starlette/httpx
+deprecation warning. Both composers pass. Owner OpenAPI export/check passes; generated
+wire types use the existing pinned local API-client tool, with no hand edits/dependency
+changes. The machine receipt retains source/reference/log hashes and exact native-stage
+receipts; private operation journals are fsynced before command execution.
+
+Root-owned native drivers, in execution order, are `prepare_native.py`,
+`rehearse22.py`, `rehearse23.py`, `qualify_migrations.py`, `current_clean.py`,
+`prepare_cohorts.py` (explicit current_clean input), language/person qualifiers,
+`legacy_adopt.py`, transition qualifier, `release_gate.py`, `supplement.py`.
+Each uses the existing disposable Leave run88a737dd-ad7b-429a-a83c-5d103716d659,
+DB55582/Auth55581, and synthetic scratch databases. No connection/mutation to KDG.
+Repeated execution requires reviewed fresh fixture/output paths; these are not reset
+scripts or a supported live provisioning tool. The normal stack stop preserves volumes.
+
+## Failed attempts and recovery
+
+Failing-first parser rejection and actual API404 are retained in `red.json`; the initial
+migration-only environment lacked httpx and is recorded as an environment failure,
+not acceptance evidence. New preference tests initially failed17 cases. Native reference
+rehearsal exposed the temporary schema permission needed to replace an authority-owned
+routine and a PL/pgSQL CASE syntax issue; both were fixed before reference publication.
+
+The first person native attempt committed partial, valid synthetic outcomes before a
+restricted-caller error-mapping assertion failed. Its database and receipts were kept;
+`person-native-initial-reconciliation.json` records counts and the limitation that its
+original random operation IDs were not durably journaled. The corrected final qualifier
+uses an exclusive fsynced attempt journal and a fresh prepared current_clean case; no
+blind replay, reset or receipt replacement. Source tests observed42501 mapping failure
+before its correction. Strict privilege proofs now require42501 rather than accepting
+arbitrary SQL/transport failure.
+
+Initial broad regression:1,922 pass/2fail. One test assumed21 remained the head; it now
+retains21/22 verification but requires23 for current-head acceptance. The other exposed
+FastAPI OpenAPI security merging credentials as alternatives; the generated contract now
+requires the same service-and-user conjunction enforced at runtime. Final regression
+passes. All earlier logs remain alongside final frames.
+
+## Impact decisions
+
+- Scaffold: owner-local migration/catalog/native fixture patterns proven with this consumer;
+  no new generic delivery workflow or scaffold schema/runtime engine is needed.
+- Shared UI: none; this delivery supplies persistence/HTTP only. Later user-facing personal
+  preferences follow immediate saving conventions and approved failure presentation.
+- Agent context: existing ownership, ATDD and migration instructions suffice; no change.
+- Documentation: owner migration runbook, mutable inventory, Leave tracker/handoff and this
+  requirement/evidence mapping updated together; historical records remain historical.
+- ADR: existing accepted decisions cover person/account/actor separation, attribution,
+  structural constraints, short transactions and controlled release; no new decision.
--- /dev/null
+++ b/apps/leave/docs/testing/evidence/e1-identity-links-preferences-20261026.json
@@ -0,0 +1,764 @@
+{
+  "auth_port": 55581,
+  "baseline_commit": "6926cb527e319e1842c105c06fcd5d5fabac4a45",
+  "database_port": 55582,
+  "date": "2026-10-26",
+  "excluded_concurrent_owner_files": [
+    "services/access/deployment/Dockerfile",
+    "services/access/deployment/Dockerfile.dockerignore",
+    "services/access/deployment/runtime.env.example",
+    "services/access/tests/studies_types.test.ts"
+  ],
+  "installed_packages": {
+    "Mako": "1.4.3",
+    "MarkupSafe": "3.0.4",
+    "Pygments": "2.21.0",
+    "SQLAlchemy": "2.1.4",
+    "alembic": "1.20.0",
+    "annotated-doc": "0.0.5",
+    "annotated-types": "0.8.0",
+    "anyio": "4.15.1",
+    "certifi": "2026.7.22",
+    "click": "8.5.0",
+    "fastapi": "0.143.0",
+    "h11": "0.16.0",
+    "httpcore": "1.0.9",
+    "httpx": "0.28.1",
+    "idna": "3.20",
+    "iniconfig": "2.3.1",
+    "opentelemetry-api": "1.45.1",
+    "packaging": "26.3",
+    "pluggy": "1.7.0",
+    "psycopg": "3.3.6",
+    "psycopg-binary": "3.3.6",
+    "pydantic": "2.14.1",
+    "pydantic_core": "2.50.1",
+    "pytest": "9.1.1",
+    "rfc8785": "0.1.4",
+    "starlette": "1.8.0",
+    "typing-inspection": "0.4.4",
+    "typing_extensions": "4.16.0",
+    "uvicorn": "0.54.0"
+  },
+  "lifecycle": {
+    "normal_stop_exit_code": 0,
+    "runtime_ready_after_stop": false,
+    "volumes_preserved": true
+  },
+  "limits": [
+    "Synthetic disposable Leave only; no KDG mutation or live migration/activation.",
+    "No Access grant effectiveness, People/Leave integration or translation/UI proof.",
+    "Provider deletion not performed; explicit synthetic manual replacement mapping preserves old attribution.",
+    "No production user profiles, tokens, passwords, email addresses or documents are published.",
+    "Private drivers/fixtures and failed frames remain local; pinned receipts reference their exact bytes."
+  ],
+  "operation_journals": {
+    "language-native-proof.json.attempts.jsonl": "720cf8e9b57d5026393a72a5204eed0e0cff4ffdd121d5ea101f03a68cc9de98",
+    "person-native-final-proof.json.attempts.jsonl": "c50e1b76233c761be48a5088b6e83cf58d5d397bd97b985cd6582a89d7daa83a",
+    "supplement-attempts.jsonl": "e50a070ec69f9b0e4351e2217d245e16ce8d08c0645386f19ddf724d34738abc",
+    "transition-native-proof.json.attempts.jsonl": "9c25f45c21376200a8c33eb2d88b49692034f4f81ce543d05030441557d26e13"
+  },
+  "preexisting_identity_files_preserved": {
+    "services/access/identity-migrations/account-actor-ensure-reference.json": "9502c7183ed38c6f81a3de6f578e04e6feb81059c56fdbbc44045b6f6054eb50",
+    "services/access/identity-migrations/active-membership-index-reference.json": "b710b943ecb95e4b7cbce9eb77debad8f1ad181c40a2532ff87cd85be317033b",
+    "services/access/identity-migrations/actor-reference.json": "c83985f3761cbac85666118fdbbd140d324a424a031baea69b6f174d4585cd1a",
+    "services/access/identity-migrations/authority-reference.json": "2f378cf2e9641bf60a84be4efda88c395a951c1032499d68c13fee878c13a81e",
+    "services/access/identity-migrations/check-reader-bridge-reference.json": "154c165f0f5635d42f2ecca1a0b75033be0aa7ef344353042cbcfc3ed72770a7",
+    "services/access/identity-migrations/command-reference.json": "ebe11f9cd4dbed35496488e6eb21b5c6af4c3c8f767447fd1e1ad7fb2c2c1188",
+    "services/access/identity-migrations/env.py": "0ddde18b0594e24318afc857a52f6a503f84510c2556e8d0a10b5b70201198de",
+    "services/access/identity-migrations/identity_studies_catalog.py": "1ae89cafe1aa9d4cd1556a4127c50c34588b2322a357d32e3bb8f0184587ff15",
+    "services/access/identity-migrations/legacy-role-reference.json": "983d00ac73bfc9d86188ce166cece3c246926f169b9993af0141a527d8bbd0aa",
+    "services/access/identity-migrations/membership-actor-attribution-reference.json": "2204a3ca4323bf9693aacc5f4202d2aab1516ac395e71516df2d8f702298a715",
+    "services/access/identity-migrations/membership-binding-reference.json": "43bf6d868efb7234ebd8199d884f7cafcca018a2fd274df6329187381a6827f3",
+    "services/access/identity-migrations/membership-join-command-reference.json": "8e6a0b7f61535e0c541b7e80836e1431331ddb37a5ad57432a800b02e4ebd5df",
+    "services/access/identity-migrations/membership-retention-reference.json": "6476b2210402434fd4fa732a7ab882dc8ca02cdbc694c94955647f43d696cf81",
+    "services/access/identity-migrations/membership-retire-command-reference.json": "71bd766de85d53269c7f972851442eacdfea45f4d785589d42abb3d2a38ec488",
+    "services/access/identity-migrations/membership-retirement-reference.json": "63543e9abe478ddc277cb00f8f241b181dd3e88c8eb29be827fc17835c3cfab0",
+    "services/access/identity-migrations/organization-reference.json": "5eeed70cf624fc548e9fcbbe13f0adfb83d7e00081def9e71b69e644afd2e6ae",
+    "services/access/identity-migrations/organization-target-reference.json": "ac95baf560fd71eef4fa4867e45cc79fb22072c16ebb1dce80185bf524730235",
+    "services/access/identity-migrations/profile-reference.json": "05ccb6afc5c546d18ea16747a59d4e63c6f8576718d885b43ecc03e676779868",
+    "services/access/identity-migrations/projection-reference.json": "6cc6467bef0ba9c744cb53f9c2bb8542412a660c1a161f2be76fd3fa1d0a85a9",
+    "services/access/identity-migrations/pyproject.toml": "94f9ad951f5b918d284025821374d4aa4d777ee915811c0d32a411144faae434",
+    "services/access/identity-migrations/reference.json": "ae183b435b2659efbe1a9f2ffdf3eaf1b8d64b2f9256ea72927b6f78453beb00",
+    "services/access/identity-migrations/source-pins.json": "0f28f5840356dfb04a9209cf56e8f693028e1873d1ef18392cd7bb478713804f",
+    "services/access/identity-migrations/studies-setup-reference.json": "87a95ea22f9d2314fc81eaf7ac9f9f1150b1ee169d83078900d37fb9235b2f6d",
+    "services/access/identity-migrations/studies_migration_support.py": "2d92f0ec27003fdbdbc1dd4d68888471aa645b895bb7f6d37945a95b6b88766a",
+    "services/access/identity-migrations/target-reference.json": "7e7dea28f7d1659b8793b7286de4dbddd7a22b81947db5644595f37e2f1299ae",
+    "services/access/identity-migrations/token-hook-reference.json": "f227a7839ba8e04fe1626254e91678c73cf3fc2aa5e38fdb0a5b1ec6a3633263",
+    "services/access/identity-migrations/uv.lock": "74d94dbb7b89d8f75d887dcab613c12fb4980ab90a5c0ad52e2b7ba9e88dbf4e",
+    "services/access/identity-migrations/versions/0001_baseline.py": "4b33bc6021e217fd96e5ef786ac2481e614932ee1c15a249c24bbfb55a40ef9f",
+    "services/access/identity-migrations/versions/0002_actor_registry.py": "77c77c8f5db450c48b5a667368254ee8d521e453950e8b5dd5d27c0efbc7c4d5",
+    "services/access/identity-migrations/versions/0003_current_account_actor.py": "31925c2e52ed62d48a4b2bea1b034b8146ecbe41f4e4b93b58db26a5c708b780",
+    "services/access/identity-migrations/versions/0004_current_account_organization.py": "fd016959f0fe2cdb733b0024b866ceeb96c123a87df18090ca1e1195ce859abf",
+    "services/access/identity-migrations/versions/0005_operator_authority.py": "be31c3d4e83837faf4e6f05c5a599e1e50e795ed94149da5180aa070d5dcac9b",
+    "services/access/identity-migrations/versions/0006_actor_command.py": "7da9c22b372729985df6614c2d7dd01555c1c2c2ac7ddd808ab2fdc6c2e75273",
+    "services/access/identity-migrations/versions/0007_organization_targets.py": "4b33697b0dc527c50cfa2d8b91d8d69e6f54af102b955b7384afa09842771727",
+    "services/access/identity-migrations/versions/0008_profile_fields.py": "25b1c51480aef40fad8a415d7dfd02f84a390e349bb38f1014fd3662e195a7c7",
+    "services/access/identity-migrations/versions/0009_legacy_roles.py": "50407446f35645e2a239ef7aa0b41f1d2668c30c6396a1cfd4bb9d0d719cab63",
+    "services/access/identity-migrations/versions/0010_token_hook.py": "6f748bb499f53ed72e03eb18982e086ab7603a57b27c2539bb8659a01c544595",
+    "services/access/identity-migrations/versions/0011_membership_binding.py": "44072efb27ac625f2452ded35be12514ffdbe4de3192bb7e1e6c94a49cbb61e3",
+    "services/access/identity-migrations/versions/0012_membership_retention.py": "d150cec639791529494cbb7857093358bd2243ec43533561046a56c2344c4dab",
+    "services/access/identity-migrations/versions/0013_membership_retirement.py": "4dbefed1d54829eaefcbd6f1f9f6bb27d4a41cdbde23f3ad771d6dea166385e0",
+    "services/access/identity-migrations/versions/0014_active_membership_index.py": "1df16b4b819b2bcff0145d6f1bada7779336b56101a06bfc325c272622c8e637",
+    "services/access/identity-migrations/versions/0015_membership_actor_attribution.py": "70be70971e7f06475e2fe365dfaed9c8e8e5d96d11edc0375e4b114696126742",
+    "services/access/identity-migrations/versions/0016_membership_retire_command.py": "3962b69ff0136d7cbae40c265f633b172a831a8958712d4c939a8365b5437ded",
+    "services/access/identity-migrations/versions/0017_membership_join_command.py": "4b600f96f3cfe7327eea09d7635f1aa9ab0e1d099c535d36e96786f72fd9117c",
+    "services/access/identity-migrations/versions/0018_account_actor_ensure.py": "909751f004f90dcee50a1408123c629ad5262a52158c9989ac2e8e197834935f",
+    "services/access/identity-migrations/versions/0019_organization_target.py": "beca1f2caacdf420cfa8d0dee8af00173beab8cc50fab02dd5bcae217d05dc9c",
+    "services/access/identity-migrations/versions/0020_check_reader_bridge.py": "c9563431b70ffe73edd57deb264fefee4e64a063647c9a8583c09dd2e8b0f0e7",
+    "services/access/identity-migrations/versions/0021_studies_account_setup.py": "5f5aba7996c879775582ea2d08d625968366cb95629ed314ec340846840f014c"
+  },
+  "private_driver_sha256": {
+    "current_clean.py": "d9c4862485d640176cf41d050160b6ac241fb50be5a6bb66d3262f7ddc602da3",
+    "legacy_adopt.py": "b7ddc05f164dc4054e81e6a4953c27ffe3b7b6109d6f8f6b4e42e47e9329082f",
+    "prepare_cohorts-initial-source.py": "46f89e5b8de82746ea986d053e3c3dd50961ed3009b625abca95b0902dad24a6",
+    "prepare_cohorts.py": "f286e79030b98ec310923a9eb93183699867c4515f5f708d074ed98876932a58",
+    "prepare_native.py": "19226279ba4fb1563fe4ba15581177aa6bd28dff564894098613c366919d923c",
+    "qualify_migrations.py": "3defb69171c804121f7f2fd684c6322bebd97dc78c74615bf69ff3e05d0692f6",
+    "record_delivery.py": "e5618ad8842824bbb8d1afa650d464d472dc4ac7b42cf183720ecbe8c6c8a4a5",
+    "rehearse22.py": "dd60a8409993852bd94c5c2e82331e95f938ea4cc288b56338115d1585a518b5",
+    "rehearse23.py": "2781b051be91c55161b632e8ab6ec958b1e76de770e75579cb910d9de292ed0c",
+    "release_gate.py": "806a1e1aac7ce103eeb7d9409009ee587c3b25bbbeb30a471c4dce0240ef5df3",
+    "stage_review.py": "e9cc427dde0748b890ae0fe173726322e3d70b24d46eb0712a32dead79d5a2e2",
+    "supplement.py": "a01bfaa0bdd4150081bcb0a3bcf471b8eec9ed867669751d0c4c5ee06ee19a15"
+  },
+  "proofs": {
+    "current-clean-proof.json": {
+      "argv": [
+        "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+        "-I",
+        "-B",
+        "-m",
+        "alembic",
+        "-c",
+        "services/access/identity-alembic.ini",
+        "upgrade",
+        "head"
+      ],
+      "database": "idb_88a737ddad7b_a9b16a02_current_clean",
+      "empty_business_tables": true,
+      "head": "identity_0023",
+      "log_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+      "status": "passed"
+    },
+    "language-native-proof.json": {
+      "checks": [
+        "actual-local-auth-and-known-preference-absence",
+        "desired-portuguese-retry-conflict-account-isolation-and-org-independence",
+        "concurrent-same-revision-one-write",
+        "required-outcome-failure-rolls-back-preference-write",
+        "lost-response-original-outcome-and-current-authentication",
+        "restricted-runtime-denials-and-forged-jwt-cannot-switch-account",
+        "no-implicit-person-actor-employment-membership-or-grants"
+      ],
+      "database": "idb_88a737ddad7b_a9b16a02_current_clean",
+      "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+      "source_sha256": {
+        "services/access/identity-migrations/versions/0023_language_preferences.py": "f1666f0cebb236fdc90d2d305ea0e9d607c0c77dd0a8ce82be3c88ee6df4b0aa",
+        "services/access/identity_preferences.py": "e8d367c4d80eef56c6ee29929d009d0860d6b783326244931eecbd50c77edca8",
+        "services/access/main.py": "8c4040039c92c7337821a8f9e10d7e39af4f7865061e8624e3f923a85ca8fd43",
+        "services/access/tests/qualify_language_preferences.py": "d524368dea174c428d5d6032242437d7cb83cd13ae53ff4b37566ff81c8c11dd"
+      },
+      "status": "passed"
+    },
+    "legacy-adopt-preservation.json": {
+      "argv": [
+        "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+        "-I",
+        "-B",
+        "-m",
+        "alembic",
+        "-c",
+        "services/access/identity-alembic.ini",
+        "upgrade",
+        "head"
+      ],
+      "database": "idb_88a737ddad7b_legacy_22aa901e",
+      "head": "identity_0023",
+      "legacy_baseline_sources": {
+        "platform/supabase/migrations/20250815110000_platform_create_identity_schema.sql": "cad9d5f3e5be38efdcf39ab338c06ecc693758f965234b0e5782c00480a61992",
+        "platform/supabase/migrations/20250815150000_platform_auth-hook.sql": "3286922124a974349691fe88ede59a595409df86a94654b713bb82a68cbf828d",
+        "platform/supabase/migrations/20250815160000_platform_create_audit_log_tbl.sql": "32cc49339c0ec9029261528c71e65246fd430498c7b693f31794489235c67b35",
+        "platform/supabase/migrations/20250815170000_platform_create_audit_triggers.sql": "853882974e29bba54c40de0ccb47d17362fd33e2ce2c4b940353388f364c1e01",
+        "platform/supabase/migrations/20250815180000_platform_add_get_user_roles_function.sql": "d3683ac1cba6b78ba4cad7086a2f6868a44aa116b3c3f76de77572a3d1066ace",
+        "platform/supabase/migrations/20250815210000_platform_multitenancy_orgs.sql": "f7a1f2bf26f5f72807d1451de441f53291562b4c41e3ae75e03957c11b0c8d20",
+        "services/access/tools/identity_bridge.sql": "e4063529f1dd589a7269bdcff3ec5695ed599ab1e1df6ecfc3f9042765fa90fc"
+      },
+      "migration_log_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+      "original_business_row_hashes": {
+        "memberships": "5b80ff10ec5f1a5e743646a06b18b0b0fafd5d48e76ae219e804e14497020746",
+        "organizations": "e8a66cc31897c0898c306eeafa9299817878593b7de01dba3bdc40aae152cfeb",
+        "profiles": "21c74d27a9c1d01b3362976884beeec65232a373002085ebe27c6331361f1b40",
+        "roles": "45a8594b5f7ce3e4ddea6fb83b39a7076019c2d7ab849a03948e7542cc23719f"
+      },
+      "same_rows_after_adoption": true,
+      "status": "passed"
+    },
+    "native-migration-matrix.json": {
+      "limits": "Existing21 substrate upgraded to23; current full clean bootstrap and release gate remain separate checks.",
+      "results": [
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-c",
+            "import sys;sys.path.insert(0,'services/access/identity-migrations');import identity_baseline as b\noriginal=b.verify_owned_postcondition\ndef verify(c,require_head=False):\n original(c,require_head=require_head)\n if require_head:\n  assert c.exec_driver_sql(\"SELECT to_regclass('identity.account_language_preference') IS NOT NULL\").scalar_one()\n  print('postcondition23_checked_then_injected',flush=True)\n  raise b.BaselineError('identity_test_postcondition_failure')\nb.verify_owned_postcondition=verify\nfrom alembic.config import Config\nfrom alembic import command\ncommand.upgrade(Config('services/access/identity-alembic.ini'),'head')\n"
+          ],
+          "case": "failure",
+          "elapsed_seconds": 1.194,
+          "exit_code": 1,
+          "label": "migration-postcondition-failure",
+          "log": "migration-postcondition-failure-56751b9e.log",
+          "sha256": "2828b33626ab61f54c7d6641d6caa5fbd2aafd7123837bb3b3bcd319251156b8",
+          "state": {
+            "head": "identity_0021",
+            "person": null,
+            "preferences": null
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "failure",
+          "elapsed_seconds": 1.193,
+          "exit_code": 0,
+          "label": "migration-forward-retry",
+          "log": "migration-forward-retry-db8275f6.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "reference",
+          "elapsed_seconds": 1.153,
+          "exit_code": 0,
+          "label": "migration-upgrade-reference",
+          "log": "migration-upgrade-reference-7348847f.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "reference",
+          "elapsed_seconds": 0.799,
+          "exit_code": 0,
+          "label": "migration-repeat-reference",
+          "log": "migration-repeat-reference-0e497ea3.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "upgrade",
+          "elapsed_seconds": 1.365,
+          "exit_code": 0,
+          "label": "migration-upgrade-upgrade",
+          "log": "migration-upgrade-upgrade-0f3951fd.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "upgrade",
+          "elapsed_seconds": 0.889,
+          "exit_code": 0,
+          "label": "migration-repeat-upgrade",
+          "log": "migration-repeat-upgrade-6b000319.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "clean",
+          "elapsed_seconds": 1.708,
+          "exit_code": 0,
+          "label": "migration-upgrade-clean",
+          "log": "migration-upgrade-clean-c926771a.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        },
+        {
+          "argv": [
+            "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+            "-I",
+            "-B",
+            "-m",
+            "alembic",
+            "-c",
+            "/home/ck/repos/innodat/agriplatform/services/access/identity-alembic.ini",
+            "upgrade",
+            "head"
+          ],
+          "case": "clean",
+          "elapsed_seconds": 0.947,
+          "exit_code": 0,
+          "label": "migration-repeat-clean",
+          "log": "migration-repeat-clean-ee6a08ee.log",
+          "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
+          "state": {
+            "head": "identity_0023",
+            "person": "identity.person",
+            "preferences": "identity.account_language_preference"
+          }
+        }
+      ],
+      "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+      "source_hashes": {
+        "services/access/identity-migrations/account-actor-ensure-reference.json": "9502c7183ed38c6f81a3de6f578e04e6feb81059c56fdbbc44045b6f6054eb50",
+        "services/access/identity-migrations/active-membership-index-reference.json": "b710b943ecb95e4b7cbce9eb77debad8f1ad181c40a2532ff87cd85be317033b",
+        "services/access/identity-migrations/actor-reference.json": "c83985f3761cbac85666118fdbbd140d324a424a031baea69b6f174d4585cd1a",
+        "services/access/identity-migrations/authority-reference.json": "2f378cf2e9641bf60a84be4efda88c395a951c1032499d68c13fee878c13a81e",
+        "services/access/identity-migrations/check-reader-bridge-reference.json": "154c165f0f5635d42f2ecca1a0b75033be0aa7ef344353042cbcfc3ed72770a7",
+        "services/access/identity-migrations/command-reference.json": "ebe11f9cd4dbed35496488e6eb21b5c6af4c3c8f767447fd1e1ad7fb2c2c1188",
+        "services/access/identity-migrations/env.py": "0ddde18b0594e24318afc857a52f6a503f84510c2556e8d0a10b5b70201198de",
+        "services/access/identity-migrations/identity_baseline.py": "7b746bf03fbe0171f52e160a1573350de1462d553a1365af79640e9bb6233bd6",
+        "services/access/identity-migrations/identity_person_catalog.py": "46358a57e838fd226da0ff2c0c58864facc3c6335d35a0e5d21d0ecb31db5bbf",
+        "services/access/identity-migrations/identity_preferences_catalog.py": "91c34ca69326be2097462a84863aca1f7546d05789f730ad5696cbcb1b0731f4",
+        "services/access/identity-migrations/identity_studies_catalog.py": "1ae89cafe1aa9d4cd1556a4127c50c34588b2322a357d32e3bb8f0184587ff15",
+        "services/access/identity-migrations/language-preferences-reference.json": "08bcb562cae058c970b35e30676770e5572d9b6ba0edf17377a0570341c3321a",
+        "services/access/identity-migrations/legacy-role-reference.json": "983d00ac73bfc9d86188ce166cece3c246926f169b9993af0141a527d8bbd0aa",
+        "services/access/identity-migrations/membership-actor-attribution-reference.json": "2204a3ca4323bf9693aacc5f4202d2aab1516ac395e71516df2d8f702298a715",
+        "services/access/identity-migrations/membership-binding-reference.json": "43bf6d868efb7234ebd8199d884f7cafcca018a2fd274df6329187381a6827f3",
+        "services/access/identity-migrations/membership-join-command-reference.json": "8e6a0b7f61535e0c541b7e80836e1431331ddb37a5ad57432a800b02e4ebd5df",
+        "services/access/identity-migrations/membership-retention-reference.json": "6476b2210402434fd4fa732a7ab882dc8ca02cdbc694c94955647f43d696cf81",
+        "services/access/identity-migrations/membership-retire-command-reference.json": "71bd766de85d53269c7f972851442eacdfea45f4d785589d42abb3d2a38ec488",
+        "services/access/identity-migrations/membership-retirement-reference.json": "63543e9abe478ddc277cb00f8f241b181dd3e88c8eb29be827fc17835c3cfab0",
+        "services/access/identity-migrations/organization-reference.json": "5eeed70cf624fc548e9fcbbe13f0adfb83d7e00081def9e71b69e644afd2e6ae",
+        "services/access/identity-migrations/organization-target-reference.json": "ac95baf560fd71eef4fa4867e45cc79fb22072c16ebb1dce80185bf524730235",
+        "services/access/identity-migrations/person-links-reference.json": "440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989",
+        "services/access/identity-migrations/profile-reference.json": "05ccb6afc5c546d18ea16747a59d4e63c6f8576718d885b43ecc03e676779868",
+        "services/access/identity-migrations/projection-reference.json": "6cc6467bef0ba9c744cb53f9c2bb8542412a660c1a161f2be76fd3fa1d0a85a9",
+        "services/access/identity-migrations/reference.json": "ae183b435b2659efbe1a9f2ffdf3eaf1b8d64b2f9256ea72927b6f78453beb00",
+        "services/access/identity-migrations/source-pins.json": "0f28f5840356dfb04a9209cf56e8f693028e1873d1ef18392cd7bb478713804f",
+        "services/access/identity-migrations/studies-setup-reference.json": "87a95ea22f9d2314fc81eaf7ac9f9f1150b1ee169d83078900d37fb9235b2f6d",
+        "services/access/identity-migrations/studies_migration_support.py": "2d92f0ec27003fdbdbc1dd4d68888471aa645b895bb7f6d37945a95b6b88766a",
+        "services/access/identity-migrations/target-reference.json": "7e7dea28f7d1659b8793b7286de4dbddd7a22b81947db5644595f37e2f1299ae",
+        "services/access/identity-migrations/token-hook-reference.json": "f227a7839ba8e04fe1626254e91678c73cf3fc2aa5e38fdb0a5b1ec6a3633263",
+        "services/access/identity-migrations/versions/0001_baseline.py": "4b33bc6021e217fd96e5ef786ac2481e614932ee1c15a249c24bbfb55a40ef9f",
+        "services/access/identity-migrations/versions/0002_actor_registry.py": "77c77c8f5db450c48b5a667368254ee8d521e453950e8b5dd5d27c0efbc7c4d5",
+        "services/access/identity-migrations/versions/0003_current_account_actor.py": "31925c2e52ed62d48a4b2bea1b034b8146ecbe41f4e4b93b58db26a5c708b780",
+        "services/access/identity-migrations/versions/0004_current_account_organization.py": "fd016959f0fe2cdb733b0024b866ceeb96c123a87df18090ca1e1195ce859abf",
+        "services/access/identity-migrations/versions/0005_operator_authority.py": "be31c3d4e83837faf4e6f05c5a599e1e50e795ed94149da5180aa070d5dcac9b",
+        "services/access/identity-migrations/versions/0006_actor_command.py": "7da9c22b372729985df6614c2d7dd01555c1c2c2ac7ddd808ab2fdc6c2e75273",
+        "services/access/identity-migrations/versions/0007_organization_targets.py": "4b33697b0dc527c50cfa2d8b91d8d69e6f54af102b955b7384afa09842771727",
+        "services/access/identity-migrations/versions/0008_profile_fields.py": "25b1c51480aef40fad8a415d7dfd02f84a390e349bb38f1014fd3662e195a7c7",
+        "services/access/identity-migrations/versions/0009_legacy_roles.py": "50407446f35645e2a239ef7aa0b41f1d2668c30c6396a1cfd4bb9d0d719cab63",
+        "services/access/identity-migrations/versions/0010_token_hook.py": "6f748bb499f53ed72e03eb18982e086ab7603a57b27c2539bb8659a01c544595",
+        "services/access/identity-migrations/versions/0011_membership_binding.py": "44072efb27ac625f2452ded35be12514ffdbe4de3192bb7e1e6c94a49cbb61e3",
+        "services/access/identity-migrations/versions/0012_membership_retention.py": "d150cec639791529494cbb7857093358bd2243ec43533561046a56c2344c4dab",
+        "services/access/identity-migrations/versions/0013_membership_retirement.py": "4dbefed1d54829eaefcbd6f1f9f6bb27d4a41cdbde23f3ad771d6dea166385e0",
+        "services/access/identity-migrations/versions/0014_active_membership_index.py": "1df16b4b819b2bcff0145d6f1bada7779336b56101a06bfc325c272622c8e637",
+        "services/access/identity-migrations/versions/0015_membership_actor_attribution.py": "70be70971e7f06475e2fe365dfaed9c8e8e5d96d11edc0375e4b114696126742",
+        "services/access/identity-migrations/versions/0016_membership_retire_command.py": "3962b69ff0136d7cbae40c265f633b172a831a8958712d4c939a8365b5437ded",
+        "services/access/identity-migrations/versions/0017_membership_join_command.py": "4b600f96f3cfe7327eea09d7635f1aa9ab0e1d099c535d36e96786f72fd9117c",
+        "services/access/identity-migrations/versions/0018_account_actor_ensure.py": "909751f004f90dcee50a1408123c629ad5262a52158c9989ac2e8e197834935f",
+        "services/access/identity-migrations/versions/0019_organization_target.py": "beca1f2caacdf420cfa8d0dee8af00173beab8cc50fab02dd5bcae217d05dc9c",
+        "services/access/identity-migrations/versions/0020_check_reader_bridge.py": "c9563431b70ffe73edd57deb264fefee4e64a063647c9a8583c09dd2e8b0f0e7",
+        "services/access/identity-migrations/versions/0021_studies_account_setup.py": "5f5aba7996c879775582ea2d08d625968366cb95629ed314ec340846840f014c",
+        "services/access/identity-migrations/versions/0022_person_links.py": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+        "services/access/identity-migrations/versions/0023_language_preferences.py": "f1666f0cebb236fdc90d2d305ea0e9d607c0c77dd0a8ce82be3c88ee6df4b0aa"
+      },
+      "status": "passed"
+    },
+    "native-supplement-proof.json": {
+      "checks": [
+        "person-required-business-event-failure-rolls-back-person-and-outcome",
+        "explicit-same-operation-forward-retry-after-trigger-restoration",
+        "unmapped-account-known-absence-en0-and-PUT409-no-implicit-setup",
+        "preference-server-account-attribution-and-timestamp-order"
+      ],
+      "limits": "Unmapped account uses scratch Auth table substrate, not provider login. Provider deletion not performed or needed for the manual replacement rehearsal.",
+      "source_sha256": {
+        "services/access/identity-migrations/versions/0022_person_links.py": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+        "services/access/identity_preferences.py": "e8d367c4d80eef56c6ee29929d009d0860d6b783326244931eecbd50c77edca8"
+      },
+      "status": "passed"
+    },
+    "person-native-final-proof.json": {
+      "checks": [
+        "person-create-independent-exact-retry-changed-retry-and-targeted-outcome",
+        "same-person-separate-account-actors-retained-history-and-no-conflicting-relink",
+        "inactive-account-and-runtime-command-and-outcome-denied",
+        "concurrent-identical-command-one-outcome-event",
+        "no-actor-member-or-other-owner-effects",
+        "restricted-runtime-no-raw-rows-ledger-or-ddl-and-own-person-projection"
+      ],
+      "database": "idb_88a737ddad7b_a9b16a02_current_clean",
+      "receipts": [
+        {
+          "command_version": 1,
+          "committed_at": "2026-10-26 18:54:31.364393+00:00",
+          "operation_id": "85fb8b6e-bd06-4c38-94e1-0f012a658b33",
+          "result": {
+            "command": "account.link_person",
+            "disposition": "created",
+            "event_id": "25333e55-dfd2-4cc0-9872-0eaa65a55c31",
+            "revision": "1",
+            "target": {
+              "account_id": "ce106179-1b00-4c1a-90e1-30c5f996741e",
+              "actor_id": "ce106179-1b00-4c1a-90e1-30c5f996741e",
+              "person_id": "36cf7f9c-af64-443a-8f3f-e3569a5a643e"
+            }
+          },
+          "result_version": 1,
+          "status": "committed"
+        },
+        {
+          "command_version": 1,
+          "committed_at": "2026-10-26 18:54:32.092118+00:00",
+          "operation_id": "fc843a3e-9796-4dbb-ba84-df6e18de47f4",
+          "result": {
+            "command": "account.link_person",
+            "disposition": "created",
+            "event_id": "a335ff31-74d9-4749-8ae4-818ccbb9a684",
+            "revision": "1",
+            "target": {
+              "account_id": "e669b51d-ae29-44d8-846e-a5435cbca59d",
+              "actor_id": "e669b51d-ae29-44d8-846e-a5435cbca59d",
+              "person_id": "36cf7f9c-af64-443a-8f3f-e3569a5a643e"
+            }
+          },
+          "result_version": 1,
+          "status": "committed"
+        },
+        {
+          "command_version": 1,
+          "committed_at": "2026-10-26 18:54:32.888644+00:00",
+          "operation_id": "466d3dd9-28af-46bd-b8c0-09d6cc13b771",
+          "result": {
+            "command": "account.link_person",
+            "disposition": "created",
+            "event_id": "406cbac3-0948-44df-977c-0b94a90ea48e",
+            "revision": "1",
+            "target": {
+              "account_id": "aa44ea66-c36b-4d7b-bb43-339618031651",
+              "actor_id": "aa44ea66-c36b-4d7b-bb43-339618031651",
+              "person_id": "36cf7f9c-af64-443a-8f3f-e3569a5a643e"
+            }
+          },
+          "result_version": 1,
+          "status": "committed"
+        }
+      ],
+      "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+      "source_sha256": {
+        "identity-migrations/versions/0022_person_links.py": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+        "identity_operator.py": "add8ac967ff6829e902180cf28a7f953144876b5bc4cfe6fcf1502b61bd0511a",
+        "identity_operator_input.py": "92393a72b45ec584eec19bc566e8f369ce7dd4e4cd6c6005e1fd7503e664662b",
+        "operator_cli.py": "75cb5473695476c154075ac5eccf421029366869d7fbd6438d271d2cb8eedfc6",
+        "tests/qualify_person_links.py": "969a6e94e3b45d7da50ca8ec7867495a74a50ac7435acf2cff5597c9b5292fa6"
+      },
+      "status": "passed"
+    },
+    "person-native-initial-reconciliation.json": {
+      "error_code": "person_qualification_failed_requires_reconciliation",
+      "failed_command": "qualify_person_links.py --fixture .local/leave-id-b-20261026/person-native-private.json --run-id 88a737dd-ad7b-429a-a83c-5d103716d659 --port 55582 --output .local/leave-id-b-20261026/person-native-proof.json",
+      "read_only_observation": {
+        "account_person_links": 3,
+        "outcomes": {
+          "account.link_person": 6,
+          "account_actor.ensure": 4,
+          "person.create": 2
+        },
+        "persons": 1
+      },
+      "resolution": "Unexpected42501->operation_unavailable classification fixed. Original random operations predated attempt journaling; original rows/receipts retained. Final source is requalified on fresh current-clean case with durable attempt journal.",
+      "tool_session": 72625
+    },
+    "reference22-rehearsal.json": {
+      "categories": 86,
+      "migration_sha256": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+      "prior_head_restored": "identity_0021",
+      "reference_sha256": "440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989",
+      "status": "rollback-only-rehearsal-passed"
+    },
+    "reference23-rehearsal.json": {
+      "prior_head_restored": "identity_0021",
+      "reference_sha256": "08bcb562cae058c970b35e30676770e5572d9b6ba0edf17377a0570341c3321a",
+      "source_hashes": {
+        "services/access/identity-migrations/person-links-reference.json": "440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989",
+        "services/access/identity-migrations/versions/0022_person_links.py": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+        "services/access/identity-migrations/versions/0023_language_preferences.py": "f1666f0cebb236fdc90d2d305ea0e9d607c0c77dd0a8ce82be3c88ee6df4b0aa"
+      },
+      "status": "rollback-only-rehearsal-passed"
+    },
+    "release-failure-gate-proof.json": {
+      "activation_allowed": false,
+      "argv": [
+        "/home/ck/repos/innodat/agriplatform/platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+        "-I",
+        "-B",
+        "tools/py/deploy_pts.py",
+        "--identity",
+        "--release-id",
+        "leave-id-b-failure-gate-20261026",
+        "--evidence",
+        "/home/ck/repos/innodat/agriplatform/.local/leave-id-b-20261026/release-failure-gate.json"
+      ],
+      "exit_code": 1,
+      "failure": "explicit invalid Identity mode before writes",
+      "head_preserved": "identity_0023",
+      "later_owners_not_attempted": true,
+      "limit": "Failure ordering only; no downstream owner readiness or release activation.",
+      "log_sha256": "35db7bce28f04aeb51445f49512609562c358ef8dd715e3b964b6baa7a0262c0",
+      "status": "passed"
+    },
+    "release-failure-gate.json": {
+      "activation_allowed": false,
+      "code": "migration_failed",
+      "code_revision": "cd41aea6b72593c9352e3cd67845df7e2fdce70f",
+      "finished_at": "2026-10-26T19:04:34.639676+00:00",
+      "migrations_complete": false,
+      "owners": {
+        "access": {
+          "status": "not_attempted"
+        },
+        "content": {
+          "status": "not_attempted"
+        },
+        "identity": {
+          "after": [
+            "identity_0023"
+          ],
+          "before": [
+            "identity_0023"
+          ],
+          "finished_at": "2026-10-26T19:04:34.589457+00:00",
+          "started_at": "2026-10-26T19:04:33.329022+00:00",
+          "status": "failed"
+        },
+        "pts": {
+          "status": "not_attempted"
+        }
+      },
+      "release_id": "leave-id-b-failure-gate-20261026",
+      "started_at": "2026-10-26T19:04:32.978744+00:00",
+      "working_tree_dirty": true
+    },
+    "transition-native-proof.json": {
+      "activation_gate": "Access permission consumers and later People/Leave integration remain unqualified and gated",
+      "checks": [
+        "three-independent-retained-people-and-explicit-replacement-link-distinct-actors",
+        "retire-rejoin-retained-history-old-role-hook-denial-and-delayed-command-replay",
+        "concurrent-second-organization-join-one-active-membership",
+        "current-authority-revoke-outcome-denial-and-explicit-restoration",
+        "retained-account-actor-role-and-profile-identifiers-preserved-no-replacement-access-inheritance"
+      ],
+      "database": "idb_88a737ddad7b_legacy_22aa901e",
+      "limits": [
+        "Root separately proves pre-adoption bootstrap, release failure/retry and provider account deletion.",
+        "No Access/PtS grant effectiveness or production qualification is inferred."
+      ],
+      "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+      "status": "passed"
+    }
+  },
+  "python_version": "3.15.0 (main, Oct 14 2026, 01:05:07) [Clang 23.1.3 ]",
+  "retained_artifacts": {
+    "current-clean-proof.json": {
+      "path": ".local/leave-id-b-20261026/current-clean-proof.json",
+      "sha256": "43ef17015c4eb93cb57afc7f29a169a1c463338602ba377d903a30c8a1b7dac5"
+    },
+    "language-native-proof.json": {
+      "path": ".local/leave-id-b-20261026/language-native-proof.json",
+      "sha256": "89cfeb7bd0ce4f1f282ae0dd1c1bb3f31aa8cd1bc3bb71c47ef8a3a02ed87cb2"
+    },
+    "legacy-adopt-preservation.json": {
+      "path": ".local/leave-id-b-20261026/legacy-adopt-preservation.json",
+      "sha256": "5d493ac52b7859326cadb0132ee18f24edd945036b421d3fdbf34c08a3275b7a"
+    },
+    "native-migration-matrix.json": {
+      "path": ".local/leave-id-b-20261026/native-migration-matrix.json",
+      "sha256": "6c7a860581288bf64b0ea3c28dfb1d778a42ffe0056d08201240139d85144281"
+    },
+    "native-supplement-proof.json": {
+      "path": ".local/leave-id-b-20261026/native-supplement-proof.json",
+      "sha256": "6c9ee23c0dabb1bd2f35923013ce0d8fb5832321089c3a94b59039e2fc49b6ac"
+    },
+    "owner-regression-final.log": {
+      "path": ".local/leave-id-b-20261026/owner-regression-final.log",
+      "sha256": "651dc41370053c5a7c17ccbca0c5654215e4090335f094ae12e698eabee66031"
+    },
+    "owner-regression-initial.log": {
+      "path": ".local/leave-id-b-20261026/owner-regression-initial.log",
+      "sha256": "d4ce1d00e693e25e3df5a42ebe74f9c430f9d9f5133b07a9e51c95269b6d726b"
+    },
+    "person-links-unit-red.log": {
+      "path": ".local/leave-id-b-20261026/person-links-unit-red.log",
+      "sha256": "c58af3e89184ecfd43908c7b9f3653b8d7aa2910a778b598bbc6a23459b3e2aa"
+    },
+    "person-native-final-proof.json": {
+      "path": ".local/leave-id-b-20261026/person-native-final-proof.json",
+      "sha256": "4f4edaa3f2776050d3029b79458f6f311ffc71ba3ed2f5559d22a33adee2afbb"
+    },
+    "person-native-initial-reconciliation.json": {
+      "path": ".local/leave-id-b-20261026/person-native-initial-reconciliation.json",
+      "sha256": "ade56e63e64cfb4942bfd4135c8a7aa4e9334b61b32ee2ad1549d487ef2670df"
+    },
+    "preferences-unit-red.log": {
+      "path": ".local/leave-id-b-20261026/preferences-unit-red.log",
+      "sha256": "eca24a6cd78833d82c09c952ecd774f310e9f2bb326e91bc48f14510c087082d"
+    },
+    "red.json": {
+      "path": ".local/leave-id-b-20261026/red.json",
+      "sha256": "344f76fceca9795b5b34c77880a1b1de62bed66499479794e64c03da40231e9b"
+    },
+    "reference22-rehearsal.json": {
+      "path": ".local/leave-id-b-20261026/reference22-rehearsal.json",
+      "sha256": "f9e9a821a1eeef6c0f048000918283f28ecbfc241e85b19a0647584903b8bffb"
+    },
+    "reference23-rehearsal.json": {
+      "path": ".local/leave-id-b-20261026/reference23-rehearsal.json",
+      "sha256": "65a55433ad018a66e4d829464c1fb8a2a89d8014f1201c699c04dca599ddcb2c"
+    },
+    "release-failure-gate-proof.json": {
+      "path": ".local/leave-id-b-20261026/release-failure-gate-proof.json",
+      "sha256": "66a8e8bce654a74e906e927bb33d3b71295ac6731919e18bd777cc73d9fffb1e"
+    },
+    "release-failure-gate.json": {
+      "path": ".local/leave-id-b-20261026/release-failure-gate.json",
+      "sha256": "6855305f433e487a317efc6f974f811770d2a5d9f8449375e4abc3db63924a72"
+    },
+    "transition-native-proof.json": {
+      "path": ".local/leave-id-b-20261026/transition-native-proof.json",
+      "sha256": "d6a9f7a751a1025a132bfea102ed765eac85fc5a9884e14fd389591623de0048"
+    }
+  },
+  "review": {
+    "blind": "Started then interrupted; no completed review or triage claimed.",
+    "reason": "Runtime agent thread limit rejected edge and verification reviewer launches; no complete independent review or triage is claimed.",
+    "status": "pending"
+  },
+  "run_id": "88a737dd-ad7b-429a-a83c-5d103716d659",
+  "selected_python": "platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python",
+  "selected_python_sha256": "610b28e9e2a4c0dc26e80c0f2b4f9601c379b955cce23755a75212fa984d36ce",
+  "source_sha256": {
+    "services/access/IDENTITY-MIGRATIONS.md": "e7077ab059157ada47d4589f984805f051b9f6d4fe547ea3fdcebc0201943aed",
+    "services/access/contracts/generated/.generated-files.json": "76680774d2c2ecb56ab5cac2bf8c3589e34455d97be5745c0d1c4af1fb690d45",
+    "services/access/contracts/generated/index.ts": "d3a5ba3613a12f85556c85aeccb2b3632be1325cfe0e9699c1e2c9c39d7d28e3",
+    "services/access/contracts/generated/types.gen.ts": "6f68b26f823cbaea5bf09ee6e11f7a004f78c682ee9c23fbbde9d31c8252dedb",
+    "services/access/identity-migrations/identity_baseline.py": "7b746bf03fbe0171f52e160a1573350de1462d553a1365af79640e9bb6233bd6",
+    "services/access/identity-migrations/identity_person_catalog.py": "46358a57e838fd226da0ff2c0c58864facc3c6335d35a0e5d21d0ecb31db5bbf",
+    "services/access/identity-migrations/identity_preferences_catalog.py": "91c34ca69326be2097462a84863aca1f7546d05789f730ad5696cbcb1b0731f4",
+    "services/access/identity-migrations/language-preferences-reference.json": "08bcb562cae058c970b35e30676770e5572d9b6ba0edf17377a0570341c3321a",
+    "services/access/identity-migrations/person-links-reference.json": "440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989",
+    "services/access/identity-migrations/versions/0022_person_links.py": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+    "services/access/identity-migrations/versions/0023_language_preferences.py": "f1666f0cebb236fdc90d2d305ea0e9d607c0c77dd0a8ce82be3c88ee6df4b0aa",
+    "services/access/identity_operator.py": "add8ac967ff6829e902180cf28a7f953144876b5bc4cfe6fcf1502b61bd0511a",
+    "services/access/identity_operator_input.py": "92393a72b45ec584eec19bc566e8f369ce7dd4e4cd6c6005e1fd7503e664662b",
+    "services/access/identity_preferences.py": "e8d367c4d80eef56c6ee29929d009d0860d6b783326244931eecbd50c77edca8",
+    "services/access/main.py": "8c4040039c92c7337821a8f9e10d7e39af4f7865061e8624e3f923a85ca8fd43",
+    "services/access/openapi.json": "75e6bb4fc1838e2533bc63ad236b178c202f7794cba13219cc8734c01c99b83e",
+    "services/access/operator_cli.py": "75cb5473695476c154075ac5eccf421029366869d7fbd6438d271d2cb8eedfc6",
+    "services/access/tests/language_types.test.ts": "3602db912e5fd95aa672aa8070bc4070eb99cc21e465e5cc763102a8aefe951c",
+    "services/access/tests/qualify_identity_transition.py": "4d02730ae32d1681ebadba234105f7c5a72b1a567cc301a3289318098af0369d",
+    "services/access/tests/qualify_language_preferences.py": "d524368dea174c428d5d6032242437d7cb83cd13ae53ff4b37566ff81c8c11dd",
+    "services/access/tests/qualify_person_links.py": "969a6e94e3b45d7da50ca8ec7867495a74a50ac7435acf2cff5597c9b5292fa6",
+    "services/access/tests/test_check_reader_bridge.py": "aa5ba8e9bf674bbe75b7fa0cf34d8587ed08a771f77bbe7d8d1d7476218fcb61",
+    "services/access/tests/test_identity_operator.py": "22233968d84267937c8f5b3806ff11fcedd3775a766a48f1908ec27197dd6539",
+    "services/access/tests/test_identity_transition.py": "cd86d02b2f47811c2dcf4b4b0ff5767968fa72520e6e4ac50c07a6abb8368236",
+    "services/access/tests/test_language_preferences.py": "423b82925b10e6b6669ad6f978fcf11630c63eadd44915598fcb421540f08c3e",
+    "services/access/tests/test_person_links.py": "e2071fd0b16049fef9572df662062df86826786a731971598dae9a6cebd7fba4",
+    "services/access/tools/prepare_identity_preferences_role.sql": "0da555ee5d3bf52f677572f83d55c96a0501b41816bbef56816b78517dcdd3b9"
+  },
+  "status": "implemented; independent review pending",
+  "story": "E1-ID-B",
+  "verification": {
+    "api_client_generated_check": "passed; pinned local tool source matches all4 owner files",
+    "composition_legacy": "passed",
+    "composition_owned_no_seeds": "passed",
+    "consumer_types": "passed; generated language and existing Studies types compile under unchanged TypeScript7.0.2 / Node26.11.1",
+    "openapi_export_check": "passed",
+    "owner_regression": {
+      "command": "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python -I -B -m pytest services/access/tests apps/pts/tests/test_release.py -q -p no:cacheprovider",
+      "passed": 1938,
+      "seconds": 66.91,
+      "warnings": 1
+    }
+  },
+  "working_tree_dirty": true
+}
--- a/services/access/IDENTITY-MIGRATIONS.md
+++ b/services/access/IDENTITY-MIGRATIONS.md
@@ -1761,3 +1761,134 @@
 grants. Historical Identity migrations and references remain unchanged. See the
 [enablement runbook](APPLICATION-SET-ENABLED.md) and
 [evidence](APPLICATION_SET_ENABLED_EVIDENCE.md).
+
+### E1-ID-B independent people and verified account links (Identity0022)
+
+Identity0022 adds `identity.person` independently of Auth and one permanent
+`account_person` mapping per retained account. Person IDs do not replace account,
+actor, membership or employment IDs. Several separately authorized accounts can
+share one person while retaining distinct actors and grants. No email matching,
+relink, deletion or correction command is included. Immutable mapping rows plus the
+existing compact outcome/event records retain the original verification reference.
+
+Use the existing protected Identity operator target descriptor and login. Prepare
+exact current authority for `person.create` at platform scope and
+`account.link_person` at platform scope with the intended target-account bound where
+required. Authority preparation remains controlled Identity maintenance; possession
+of a UUID, service credential or person link is never authority. Both commands use
+schema version 1 and the existing operation/reason/evidence envelope:
+
+- `person.create`: payload `{person_id, expected_absent: true}`.
+- `account.link_person`: payload `{account_id, person_id, actor_id,
+  expected_absent: true}` or the same mapping with `expected_revision: "1"`.
+  Exactly one expected-state field is permitted; `evidence_ref` is required.
+
+Run `operator_cli.py execute --owner identity --target <private descriptor>
+--command-file <explicit command file>` with the existing isolated Python. Recover
+uncertain results using the same operation ID and current authority:
+`operator_cli.py outcome --owner identity --target <private descriptor> --command
+person.create --operation-id <UUID> --person-id <UUID>`; for `account.link_person`
+include `--account-id <UUID>` as well. Lookup is exact to command and target and
+returns the original compact receipt; unresolved is not proof of failed execution.
+Conflicting retries or mappings fail without replacing history. No fresh blind retry,
+startup migration, automatic downgrade or automatic repair is authorized.
+
+`current_account_person()` is a restricted own-context projection for verified
+service adapters. A present live profile can return a missing actor/person mapping;
+that is setup-needed, whereas database failure is unavailable. Runtime resolution
+creates nothing. It must be consumed only after current authentication and relevant
+capability checks; it does not authorize arbitrary account selectors.
+
+The independently rehearsed `person-links-reference.json` and its source pin are
+required before the controlled migration route accepts Identity0022. Root records
+that reference from the new disposable Leave rehearsal; an absent reference fails
+closed. Existing references are not regenerated. Root separately proves clean and
+previous-head upgrade/repeat, real restricted permission checks, failed migration
+rollback/activation block, explicit forward retry, retained/recreated cohorts and
+previous consumer compatibility. Source tests do not establish those native results.
+
+Focused failing-first evidence: `/tmp/person-links-red.log` initially recorded five
+failures and six passes before source implementation. Root's earlier parser/API
+acceptance evidence remains `.local/leave-id-b-20261026/red.json`. Focused source
+verification used the frozen environment (no installs):
+
+```sh
+PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_person_links.py services/access/tests/test_identity_operator_input.py services/access/tests/test_identity_operator.py services/access/tests/test_operator_cli.py services/access/tests/test_identity_baseline.py services/access/tests/test_identity_composition.py services/access/tests/test_identity_organization_target.py services/access/tests/test_identity_pregrant_target.py -q
+```
+
+Result at the person/link checkpoint: **319 passed**. Requirement mapping:
+closed input/revision/UUID/no-override cases, typed compact receipts, canonical retry
+identity, exact command dispatch/outcome targets and CLI transport are in
+`test_person_links.py`; retained commands and migration dispatch remain covered by
+the affected existing operator/CLI/baseline suites. Native-only behavior is exercised
+by the root's prepared fixture and `tests/qualify_person_links.py`:
+
+```sh
+platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python -I -B services/access/tests/qualify_person_links.py --fixture <private-person-fixture> --run-id 88a737dd-ad7b-429a-a83c-5d103716d659 --port 55582 --output <fresh-private-proof-file>
+```
+
+The qualifier accepts only a caller-selected mode0600 synthetic fixture with exact
+loopback/database/login binding. It creates no Auth accounts, roles, databases,
+services or catalogue references and does not inspect historical KDG fixtures.
+It tests independent person creation; protected link creation; separate actors for
+three accounts sharing a person; exact same/changed/stale retries and lookup;
+concurrent identical commands; inactive-account and runtime denial; no actor/member
+side effects; own-person projection and raw data/ledger/DDL denials. Root must run
+and record the remaining release/lifecycle/failure stages separately. No production
+qualification is inferred.
+
+Impact decisions for this checkpoint: scaffold uses the proven existing owner-local
+command/evidence boundary; no generator change or unproven person engine. Shared UI
+has no consuming surface in this story. Agent context already covers the ownership,
+ATDD and release safeguards. Documentation is this owner runbook plus root-owned
+Leave evidence/tracking. Existing accepted ADRs remain unchanged; no new decision is
+needed for the account/person distinction already approved.
+
+### Own-account language preferences (Identity0023)
+
+Prepare `identity_preferences_runtime` on the explicitly authorized target with
+`tools/prepare_identity_preferences_role.sql`, using the true administrator through
+protected deployment tooling. The script refuses an existing role and creates a
+restricted LOGIN without a default password, memberships or application authority.
+Provision its credential separately through protected tooling; do not put it in
+source or command logs. Identity0023 verifies the role has no elevated attributes or
+membership edges and grants only schema usage plus the two preference functions.
+Runtime receives no raw preference/outcome-table or migration-ledger access.
+
+Apply Identity0023 through the existing controlled Identity upgrade route after
+Identity0022 and the independently recorded references verify. Configure the existing
+Access service with `IDENTITY_PREFERENCES_DATABASE_URL` using that restricted login
+and `IDENTITY_PREFERENCES_SERVICE_KEY`. Database URL query options are rejected.
+Requests require the verified user's bearer token and the configured `X-Service-Key`;
+authentication completes before database coordination locks. The bearer determines
+the account; query parameters and body account/organization overrides are rejected.
+
+`GET /v2/me/preferences/language` returns
+`{"preferred_locale":"en","revision":"0"}` only for known preference absence.
+Unavailable configuration/storage returns 503 `identity.preference_unavailable`.
+A live profile without a stable actor can read the default; PUT returns 409
+`identity.actor_setup_required` until controlled actor setup supplies attribution.
+Neither reading nor writing creates a person, actor, membership, employment or grant.
+No person link, organization membership or application grant is a preference prerequisite.
+
+PUT accepts exactly `operation_id` (nonzero UUID), `expected_revision` (decimal
+string, including `"0"` for absence) and `preferred_locale` (`"en"` or `"pt"`). It
+atomically commits the desired locale, next revision, server-resolved actor/UTC
+attribution and compact immutable outcome. An accepted new operation advances the
+revision even when the desired locale is unchanged. The identical operation retry
+returns its original locale/revision; changed input returns 409
+`identity.preference_operation_conflict`, and a fresh stale revision returns 409
+`identity.preference_revision_conflict`. Invalid input returns 422
+`identity.preference_invalid`. Portuguese remains the desired account preference
+across organization switches even where presentation falls back to English; this
+story supplies no translation or UI implementation. Responses use private/no-store
+cache controls.
+
+After an uncertain PUT, retry the same operation with the identical body to recover
+its original outcome; a GET shows current state and cannot prove which operation
+committed. Resolve conflicts with current state before deliberately issuing a new
+operation. Preference/outcome failure rolls back the whole local write. Migration
+failure blocks activation: reconcile actual state, retain evidence, and explicitly
+retry forward through the controlled route. Never migrate at service startup,
+automatically downgrade, repair mappings or replace uncertain operations blindly.
+Disposable native proofs do not establish production activation.
--- a/services/access/contracts/generated/.generated-files.json
+++ b/services/access/contracts/generated/.generated-files.json
@@ -4,16 +4,16 @@
     "generator": "platform-api-client",
     "template": "hey-api-0.99.0-types-v1",
     "recipe": "d3e06e4788695ffaa9ce45bcc8d62724af3870669d43ea340ea9d6342d976d3d",
-    "source": "ec5ffce94d7c02c2556b26ca67f748eb9fa9fe1a91c7b62995bbeb379f216f72"
+    "source": "f7e1acaf58db1224ad892815132a6d90347534b18ddf75248a9cdaece180285e"
   },
   "files": {
     "index.ts": {
       "classification": "generated",
-      "sha256": "0b4013e20d1cadf4718f3ad6ee2ebeee9a7c5ae0c4f141da6da426415bb79317"
+      "sha256": "d3a5ba3613a12f85556c85aeccb2b3632be1325cfe0e9699c1e2c9c39d7d28e3"
     },
     "types.gen.ts": {
       "classification": "generated",
-      "sha256": "13dba74b455d36e1dd7f3e4f891b55ff3b2d130cd875d1b52d07868a9e84fff5"
+      "sha256": "6f68b26f823cbaea5bf09ee6e11f7a004f78c682ee9c23fbbde9d31c8252dedb"
     }
   }
 }
--- /dev/null
+++ b/services/access/contracts/generated/index.ts
@@ -0,0 +1,3 @@
+// This file is auto-generated by @hey-api/openapi-ts
+
+export type { AccountDecision, AccountScope, Check, CheckError, CheckV1CheckPostData, CheckV1CheckPostError, CheckV1CheckPostErrors, CheckV1CheckPostResponse, CheckV1CheckPostResponses, CheckV2CheckPostData, CheckV2CheckPostError, CheckV2CheckPostErrors, CheckV2CheckPostResponse, CheckV2CheckPostResponses, ClientOptions, Decision, EnrollmentAck, EnrollmentResult, EnrollV2EnrollmentsScribeswellStudiesPostData, EnrollV2EnrollmentsScribeswellStudiesPostError, EnrollV2EnrollmentsScribeswellStudiesPostErrors, EnrollV2EnrollmentsScribeswellStudiesPostResponse, EnrollV2EnrollmentsScribeswellStudiesPostResponses, ErrorDetails, HealthHealthGetData, HealthHealthGetResponses, HttpValidationError, LanguagePreference, OrganizationDecision, OrganizationScope, OwnAccountScope, ReadV2MePreferencesLanguageGetData, ReadV2MePreferencesLanguageGetResponse, ReadV2MePreferencesLanguageGetResponses, StudiesError, ValidationError, WriteV2MePreferencesLanguagePutData, WriteV2MePreferencesLanguagePutResponse, WriteV2MePreferencesLanguagePutResponses } from './types.gen';
--- /dev/null
+++ b/services/access/contracts/generated/types.gen.ts
@@ -0,0 +1,496 @@
+// This file is auto-generated by @hey-api/openapi-ts
+
+export type ClientOptions = {
+    baseUrl: `${string}://${string}` | (string & {});
+};
+
+/**
+ * AccountDecision
+ */
+export type AccountDecision = {
+    /**
+     * Account Id
+     */
+    account_id: string;
+    /**
+     * Actor Id
+     */
+    actor_id: string;
+    authorization_scope: AccountScope;
+    /**
+     * Checked At
+     */
+    checked_at: string;
+    /**
+     * Decision Id
+     */
+    decision_id: string;
+    /**
+     * Permission
+     */
+    permission: 'scribeswell.studies.use';
+};
+
+/**
+ * AccountScope
+ */
+export type AccountScope = {
+    /**
+     * Kind
+     */
+    kind: 'account';
+};
+
+/**
+ * Check
+ */
+export type Check = {
+    /**
+     * Org Id
+     */
+    org_id: string;
+    /**
+     * Permission
+     */
+    permission: string;
+};
+
+/**
+ * CheckError
+ */
+export type CheckError = {
+    detail: ErrorDetails;
+};
+
+/**
+ * Decision
+ */
+export type Decision = {
+    /**
+     * Actor Id
+     */
+    actor_id: string;
+    /**
+     * Org Id
+     */
+    org_id: string;
+};
+
+/**
+ * EnrollmentAck
+ */
+export type EnrollmentAck = {
+    /**
+     * Operation Id
+     */
+    operation_id: string;
+    result: EnrollmentResult;
+    /**
+     * Status
+     */
+    status: 'committed';
+};
+
+/**
+ * EnrollmentResult
+ */
+export type EnrollmentResult = {
+    /**
+     * Account Id
+     */
+    account_id: string;
+    /**
+     * Actor Id
+     */
+    actor_id: string;
+    /**
+     * Disposition
+     */
+    disposition: 'created' | 'unchanged';
+    /**
+     * Permission
+     */
+    permission: 'scribeswell.studies.use';
+};
+
+/**
+ * ErrorDetails
+ */
+export type ErrorDetails = {
+    /**
+     * Code
+     */
+    code: string;
+};
+
+/**
+ * HTTPValidationError
+ */
+export type HttpValidationError = {
+    /**
+     * Detail
+     */
+    detail?: Array<ValidationError>;
+};
+
+/**
+ * LanguagePreference
+ */
+export type LanguagePreference = {
+    /**
+     * Preferred Locale
+     */
+    preferred_locale: 'en' | 'pt';
+    /**
+     * Revision
+     */
+    revision: string;
+};
+
+/**
+ * OrganizationDecision
+ */
+export type OrganizationDecision = {
+    /**
+     * Account Id
+     */
+    account_id: string;
+    /**
+     * Actor Id
+     */
+    actor_id: string;
+    authorization_scope: OrganizationScope;
+    /**
+     * Checked At
+     */
+    checked_at: string;
+    /**
+     * Decision Id
+     */
+    decision_id: string;
+    /**
+     * Membership Id
+     */
+    membership_id: string;
+    /**
+     * Permission
+     */
+    permission: string;
+    /**
+     * Resource Scope
+     */
+    resource_scope: ({
+        kind: 'own_account';
+    } & OwnAccountScope) | ({
+        kind: 'organization';
+    } & OrganizationScope);
+};
+
+/**
+ * OrganizationScope
+ */
+export type OrganizationScope = {
+    /**
+     * Kind
+     */
+    kind: 'organization';
+    /**
+     * Org Id
+     */
+    org_id: string;
+};
+
+/**
+ * OwnAccountScope
+ */
+export type OwnAccountScope = {
+    /**
+     * Account Id
+     */
+    account_id: string;
+    /**
+     * Kind
+     */
+    kind: 'own_account';
+};
+
+/**
+ * StudiesError
+ */
+export type StudiesError = {
+    /**
+     * Details
+     */
+    details: null;
+    /**
+     * Error
+     */
+    error: 'Request could not be completed';
+    /**
+     * Error Id
+     */
+    error_id: 'authentication_required' | 'service_access_denied' | 'access_denied' | 'identity.verification_required' | 'validation_failed' | 'authorization_unavailable' | 'identity.setup_unavailable' | 'dependency_unavailable';
+};
+
+/**
+ * ValidationError
+ */
+export type ValidationError = {
+    /**
+     * Context
+     */
+    ctx?: {
+        [key: string]: unknown;
+    };
+    /**
+     * Input
+     */
+    input?: unknown;
+    /**
+     * Location
+     */
+    loc: Array<string | number>;
+    /**
+     * Message
+     */
+    msg: string;
+    /**
+     * Error Type
+     */
+    type: string;
+};
+
+export type HealthHealthGetData = {
+    body?: never;
+    path?: never;
+    query?: never;
+    url: '/health';
+};
+
+export type HealthHealthGetResponses = {
+    /**
+     * Successful Response
+     */
+    200: unknown;
+};
+
+export type CheckV1CheckPostData = {
+    body: Check;
+    headers?: {
+        /**
+         * Authorization
+         */
+        authorization?: string;
+        /**
+         * X-Service-Key
+         */
+        'x-service-key'?: string;
+    };
+    path?: never;
+    query?: never;
+    url: '/v1/check';
+};
+
+export type CheckV1CheckPostErrors = {
+    /**
+     * Validation Error
+     */
+    422: HttpValidationError;
+};
+
+export type CheckV1CheckPostError = CheckV1CheckPostErrors[keyof CheckV1CheckPostErrors];
+
+export type CheckV1CheckPostResponses = {
+    /**
+     * Successful Response
+     */
+    200: Decision;
+};
+
+export type CheckV1CheckPostResponse = CheckV1CheckPostResponses[keyof CheckV1CheckPostResponses];
+
+export type CheckV2CheckPostData = {
+    body: {
+        /**
+         * OrganizationScope
+         */
+        authorization_scope: {
+            /**
+             * Kind
+             */
+            kind: 'organization';
+            /**
+             * Org Id
+             */
+            org_id: string;
+        };
+        /**
+         * Permission
+         */
+        permission: string;
+    } | {
+        /**
+         * AccountScope
+         */
+        authorization_scope: {
+            /**
+             * Kind
+             */
+            kind: 'account';
+        };
+        /**
+         * Permission
+         */
+        permission: 'scribeswell.studies.use';
+    };
+    headers?: {
+        /**
+         * Authorization
+         */
+        authorization?: string;
+        /**
+         * X-Service-Key
+         */
+        'x-service-key'?: string;
+    };
+    path?: never;
+    query?: never;
+    url: '/v2/check';
+};
+
+export type CheckV2CheckPostErrors = {
+    /**
+     * Response 401 Check V2 Check Post
+     *
+     * Unauthorized
+     */
+    401: CheckError | StudiesError;
+    /**
+     * Response 403 Check V2 Check Post
+     *
+     * Forbidden
+     */
+    403: CheckError | StudiesError;
+    /**
+     * Response 409 Check V2 Check Post
+     *
+     * Conflict
+     */
+    409: CheckError | StudiesError;
+    /**
+     * Response 422 Check V2 Check Post
+     *
+     * Unprocessable Content
+     */
+    422: CheckError | StudiesError;
+    /**
+     * Response 503 Check V2 Check Post
+     *
+     * Service Unavailable
+     */
+    503: CheckError | StudiesError;
+};
+
+export type CheckV2CheckPostError = CheckV2CheckPostErrors[keyof CheckV2CheckPostErrors];
+
+export type CheckV2CheckPostResponses = {
+    /**
+     * Response Check V2 Check Post
+     *
+     * Successful Response
+     */
+    200: OrganizationDecision | AccountDecision;
+};
+
+export type CheckV2CheckPostResponse = CheckV2CheckPostResponses[keyof CheckV2CheckPostResponses];
+
+export type EnrollV2EnrollmentsScribeswellStudiesPostData = {
+    /**
+     * Operation
+     */
+    body: {
+        /**
+         * Operation Id
+         */
+        operation_id: string;
+    };
+    headers?: {
+        /**
+         * Authorization
+         */
+        authorization?: string;
+        /**
+         * X-Service-Key
+         */
+        'x-service-key'?: string;
+    };
+    path?: never;
+    query?: never;
+    url: '/v2/enrollments/scribeswell-studies';
+};
+
+export type EnrollV2EnrollmentsScribeswellStudiesPostErrors = {
+    /**
+     * Unauthorized
+     */
+    401: StudiesError;
+    /**
+     * Forbidden
+     */
+    403: StudiesError;
+    /**
+     * Unprocessable Content
+     */
+    422: StudiesError;
+    /**
+     * Service Unavailable
+     */
+    503: StudiesError;
+};
+
+export type EnrollV2EnrollmentsScribeswellStudiesPostError = EnrollV2EnrollmentsScribeswellStudiesPostErrors[keyof EnrollV2EnrollmentsScribeswellStudiesPostErrors];
+
+export type EnrollV2EnrollmentsScribeswellStudiesPostResponses = {
+    /**
+     * Successful Response
+     */
+    200: EnrollmentAck;
+};
+
+export type EnrollV2EnrollmentsScribeswellStudiesPostResponse = EnrollV2EnrollmentsScribeswellStudiesPostResponses[keyof EnrollV2EnrollmentsScribeswellStudiesPostResponses];
+
+export type ReadV2MePreferencesLanguageGetData = {
+    body?: never;
+    path?: never;
+    query?: never;
+    url: '/v2/me/preferences/language';
+};
+
+export type ReadV2MePreferencesLanguageGetResponses = {
+    /**
+     * Successful Response
+     */
+    200: LanguagePreference;
+};
+
+export type ReadV2MePreferencesLanguageGetResponse = ReadV2MePreferencesLanguageGetResponses[keyof ReadV2MePreferencesLanguageGetResponses];
+
+export type WriteV2MePreferencesLanguagePutData = {
+    body: {
+        expected_revision: string;
+        operation_id: string;
+        preferred_locale: 'en' | 'pt';
+    };
+    path?: never;
+    query?: never;
+    url: '/v2/me/preferences/language';
+};
+
+export type WriteV2MePreferencesLanguagePutResponses = {
+    /**
+     * Successful Response
+     */
+    200: LanguagePreference;
+};
+
+export type WriteV2MePreferencesLanguagePutResponse = WriteV2MePreferencesLanguagePutResponses[keyof WriteV2MePreferencesLanguagePutResponses];
--- a/services/access/identity-migrations/identity_baseline.py
+++ b/services/access/identity-migrations/identity_baseline.py
@@ -26,6 +26,8 @@
 ORGANIZATION_TARGET_REVISION = 'identity_0019'
 CHECK_READER_BRIDGE_REVISION = 'identity_0020'
 STUDIES_SETUP_REVISION = 'identity_0021'
+PERSON_LINKS_REVISION = 'identity_0022'
+PREFERENCES_REVISION = 'identity_0023'
 CHECK_READER_BRIDGE_REFERENCE_SHA256 = '154c165f0f5635d42f2ecca1a0b75033be0aa7ef344353042cbcfc3ed72770a7'
 CHECK_READER = 'access_check_reader'
 ORGANIZATION_TARGET_REFERENCE_SHA256 = 'ac95baf560fd71eef4fa4867e45cc79fb22072c16ebb1dce80185bf524730235'
@@ -221,6 +223,14 @@
 
 
 def verify_catalog(connection, kind):
+    if kind == 'language_preferences':
+        from identity_preferences_catalog import verify_preferences_catalog
+        verify_preferences_catalog(connection)
+        return
+    if kind == 'person_links':
+        from identity_person_catalog import verify_person_catalog
+        verify_person_catalog(connection)
+        return
     if kind == 'studies_setup':
         from identity_studies_catalog import verify_studies_catalog
         verify_studies_catalog(connection)
@@ -439,15 +449,15 @@
 
 def verify_owned_postcondition(connection, require_head=False):
     revision = verify_owned_history(connection)
-    if require_head and revision != STUDIES_SETUP_REVISION:
+    if require_head and revision != PREFERENCES_REVISION:
         raise BaselineError('identity_unknown_history')
     verify_legacy_history(connection)
-    verify_catalog(connection, {REVISION: 'owned', ACTOR_REVISION: 'actor', PROJECTION_REVISION: 'projection', ORGANIZATION_REVISION: 'organization', AUTHORITY_REVISION: 'authority', COMMAND_REVISION: 'command', TARGET_REVISION: 'target', PROFILE_REVISION: 'profile', LEGACY_ROLES_REVISION: 'legacy_roles', TOKEN_HOOK_REVISION: 'token_hook', MEMBERSHIP_BINDING_REVISION: 'membership_binding', MEMBERSHIP_RETENTION_REVISION: 'membership_retention', MEMBERSHIP_RETIREMENT_REVISION: 'membership_retirement', ACTIVE_MEMBERSHIP_INDEX_REVISION: 'active_membership_index', MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION: 'membership_actor_attribution', MEMBERSHIP_RETIRE_COMMAND_REVISION: 'membership_retire_command', MEMBERSHIP_JOIN_COMMAND_REVISION: 'membership_join_command', ACCOUNT_ACTOR_ENSURE_REVISION: 'account_actor_ensure', ORGANIZATION_TARGET_REVISION: 'organization_target', CHECK_READER_BRIDGE_REVISION: 'check_reader_bridge', STUDIES_SETUP_REVISION:'studies_setup'}[revision])
+    verify_catalog(connection, {REVISION: 'owned', ACTOR_REVISION: 'actor', PROJECTION_REVISION: 'projection', ORGANIZATION_REVISION: 'organization', AUTHORITY_REVISION: 'authority', COMMAND_REVISION: 'command', TARGET_REVISION: 'target', PROFILE_REVISION: 'profile', LEGACY_ROLES_REVISION: 'legacy_roles', TOKEN_HOOK_REVISION: 'token_hook', MEMBERSHIP_BINDING_REVISION: 'membership_binding', MEMBERSHIP_RETENTION_REVISION: 'membership_retention', MEMBERSHIP_RETIREMENT_REVISION: 'membership_retirement', ACTIVE_MEMBERSHIP_INDEX_REVISION: 'active_membership_index', MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION: 'membership_actor_attribution', MEMBERSHIP_RETIRE_COMMAND_REVISION: 'membership_retire_command', MEMBERSHIP_JOIN_COMMAND_REVISION: 'membership_join_command', ACCOUNT_ACTOR_ENSURE_REVISION: 'account_actor_ensure', ORGANIZATION_TARGET_REVISION: 'organization_target', CHECK_READER_BRIDGE_REVISION: 'check_reader_bridge', STUDIES_SETUP_REVISION:'studies_setup', PERSON_LINKS_REVISION:'person_links', PREFERENCES_REVISION:'language_preferences'}[revision])
 
 
 def verify_owned_history(connection):
     revisions = list(connection.execute(text('SELECT version_num FROM identity.alembic_version')).scalars())
-    if revisions not in ([REVISION], [ACTOR_REVISION], [PROJECTION_REVISION], [ORGANIZATION_REVISION], [AUTHORITY_REVISION], [COMMAND_REVISION], [TARGET_REVISION], [PROFILE_REVISION], [LEGACY_ROLES_REVISION], [TOKEN_HOOK_REVISION], [MEMBERSHIP_BINDING_REVISION], [MEMBERSHIP_RETENTION_REVISION], [MEMBERSHIP_RETIREMENT_REVISION], [ACTIVE_MEMBERSHIP_INDEX_REVISION], [MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION], [MEMBERSHIP_RETIRE_COMMAND_REVISION], [MEMBERSHIP_JOIN_COMMAND_REVISION], [ACCOUNT_ACTOR_ENSURE_REVISION], [ORGANIZATION_TARGET_REVISION], [CHECK_READER_BRIDGE_REVISION], [STUDIES_SETUP_REVISION]):
+    if revisions not in ([REVISION], [ACTOR_REVISION], [PROJECTION_REVISION], [ORGANIZATION_REVISION], [AUTHORITY_REVISION], [COMMAND_REVISION], [TARGET_REVISION], [PROFILE_REVISION], [LEGACY_ROLES_REVISION], [TOKEN_HOOK_REVISION], [MEMBERSHIP_BINDING_REVISION], [MEMBERSHIP_RETENTION_REVISION], [MEMBERSHIP_RETIREMENT_REVISION], [ACTIVE_MEMBERSHIP_INDEX_REVISION], [MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION], [MEMBERSHIP_RETIRE_COMMAND_REVISION], [MEMBERSHIP_JOIN_COMMAND_REVISION], [ACCOUNT_ACTOR_ENSURE_REVISION], [ORGANIZATION_TARGET_REVISION], [CHECK_READER_BRIDGE_REVISION], [STUDIES_SETUP_REVISION], [PERSON_LINKS_REVISION], [PREFERENCES_REVISION]):
         raise BaselineError('identity_unknown_history')
     columns = connection.execute(text("SELECT column_name,data_type,character_maximum_length,is_nullable,column_default FROM information_schema.columns WHERE table_schema='identity' AND table_name='alembic_version' ORDER BY ordinal_position")).all()
     if [tuple(row) for row in columns] != [('version_num','character varying',32,'NO',None)]:
--- /dev/null
+++ b/services/access/identity-migrations/identity_person_catalog.py
@@ -0,0 +1,29 @@
+"""Independently rehearsed person-link catalog; missing evidence fails closed."""
+from hashlib import sha256
+import json
+from pathlib import Path
+from identity_studies_catalog import snapshot
+HERE=Path(__file__).parent
+REFERENCE_SHA256='440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989'
+
+def reference_document(connection):
+    """Root-only rehearsal recorder input; never approves a target at runtime."""
+    from identity_baseline import catalog_fingerprints
+    return dict(migration_sha256=sha256((HERE/'versions/0022_person_links.py').read_bytes()).hexdigest(),
+        predecessor_reference_sha256=sha256((HERE/'studies-setup-reference.json').read_bytes()).hexdigest(),
+        catalog=catalog_fingerprints(snapshot(connection)))
+
+def verify_person_catalog(connection):
+    from identity_baseline import BaselineError,trusted_check_reader_bridge_reference,compare_catalog
+    from identity_studies_catalog import REFERENCE_SHA256 as previous
+    trusted_check_reader_bridge_reference()
+    if sha256((HERE/'studies-setup-reference.json').read_bytes()).hexdigest()!=previous:
+        raise BaselineError('identity_person_reference_unavailable')
+    path=HERE/'person-links-reference.json'
+    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA256:
+        raise BaselineError('identity_person_reference_unavailable')
+    reference=json.loads(path.read_bytes())
+    actual=reference_document(connection)
+    if reference.get('migration_sha256')!=actual['migration_sha256'] or reference.get('predecessor_reference_sha256')!=actual['predecessor_reference_sha256']:
+        raise BaselineError('identity_person_reference_unavailable')
+    compare_catalog(actual['catalog'],reference['catalog'])
--- /dev/null
+++ b/services/access/identity-migrations/identity_preferences_catalog.py
@@ -0,0 +1,40 @@
+"""Source-bound preference extension of the existing Identity owner evidence."""
+from hashlib import sha256
+import json
+from pathlib import Path
+from sqlalchemy import text
+HERE=Path(__file__).parent
+REFERENCE_SHA256='08bcb562cae058c970b35e30676770e5572d9b6ba0edf17377a0570341c3321a'
+
+def snapshot(connection):
+    from identity_studies_catalog import snapshot as previous
+    from identity_baseline import QUERIES
+    result=previous(connection)
+    result['preferences_role']=[list(row) for row in connection.execute(text("SELECT rolname,rolsuper,rolinherit,rolcreaterole,rolcreatedb,rolcanlogin,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='identity_preferences_runtime'"))]
+    result['preferences_memberships']=[list(row) for row in connection.execute(text("SELECT pg_get_userbyid(roleid),pg_get_userbyid(member),admin_option FROM pg_auth_members WHERE roleid='identity_preferences_runtime'::regrole OR member='identity_preferences_runtime'::regrole"))]
+    for category in ('effective_tables','effective_columns','effective_functions','effective_schemas','effective_sequences'):
+        query=QUERIES[category].replace("'identity_migrator','access_runtime','authenticated','anon','service_role','supabase_auth_admin'","'identity_preferences_runtime'")
+        query=query.replace(" AND c.relname<>'alembic_version'",'')
+        result['preferences_'+category]=sorted([list(row) for row in connection.execute(text(query))],key=lambda row:json.dumps(row,sort_keys=True))
+    return result
+
+def reference_document(connection):
+    from identity_baseline import catalog_fingerprints
+    return dict(migration_sha256=sha256((HERE/'versions/0023_language_preferences.py').read_bytes()).hexdigest(),
+                predecessor_reference_sha256=sha256((HERE/'person-links-reference.json').read_bytes()).hexdigest(),
+                catalog=catalog_fingerprints(snapshot(connection)))
+
+def verify_preferences_catalog(connection):
+    from identity_baseline import BaselineError,compare_catalog,trusted_check_reader_bridge_reference
+    import identity_studies_catalog as studies
+    import identity_person_catalog as person
+    trusted_check_reader_bridge_reference()
+    for filename,expected,migration in [('studies-setup-reference.json',studies.REFERENCE_SHA256,'0021_studies_account_setup.py'),('person-links-reference.json',person.REFERENCE_SHA256,'0022_person_links.py')]:
+        path=HERE/filename
+        if not path.is_file() or sha256(path.read_bytes()).hexdigest()!=expected:raise BaselineError('identity_preferences_reference_unavailable')
+        if json.loads(path.read_bytes()).get('migration_sha256')!=sha256((HERE/'versions'/migration).read_bytes()).hexdigest():raise BaselineError('identity_preferences_reference_unavailable')
+    path=HERE/'language-preferences-reference.json'
+    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA256:raise BaselineError('identity_preferences_reference_unavailable')
+    expected=json.loads(path.read_bytes());actual=reference_document(connection)
+    if expected.get('migration_sha256')!=actual['migration_sha256'] or expected.get('predecessor_reference_sha256')!=actual['predecessor_reference_sha256']:raise BaselineError('identity_preferences_reference_unavailable')
+    compare_catalog(actual['catalog'],expected['catalog'])
--- /dev/null
+++ b/services/access/identity-migrations/language-preferences-reference.json
@@ -0,0 +1,378 @@
+{
+  "catalog": {
+    "access_command_owner_target_dependencies": {
+      "rows": 3,
+      "sha256": "061d919a6bbcec1617110a3b57be5e615e8175a10c4f1c274925e394c6b7eb67"
+    },
+    "access_command_owner_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_command_owner_target_role": {
+      "rows": 1,
+      "sha256": "4f485b1a526e56f65f921c86fd7b55443deff71743cdf3b98dda8a0feee6d487"
+    },
+    "access_setup_target_reader_target_dependencies": {
+      "rows": 2,
+      "sha256": "5f9d4db692ee8ad4321fad67baf196cc5c2e3f4679488d25f3627040fa2d5290"
+    },
+    "access_setup_target_reader_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_setup_target_reader_target_role": {
+      "rows": 1,
+      "sha256": "b030aca1256b6d52c378ea4a4f4d2fa3e1ec32e6d4568269adef52b7ab7ac835"
+    },
+    "access_target_reader_target_dependencies": {
+      "rows": 3,
+      "sha256": "13527b38e516c0ab947cda4ac1755e5df2b9bc1944dbad62d7c13bed3e5cd7bd"
+    },
+    "access_target_reader_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_target_reader_target_role": {
+      "rows": 1,
+      "sha256": "077cf5d919556a83b16d4e273ec929c60355917b48a0a37371fccdd820b09ee2"
+    },
+    "account_verification_dependencies": {
+      "rows": 17,
+      "sha256": "04be38cd34dba2d62054660b409a75d03bf05a8ac137fb627f8742351c6f0dd8"
+    },
+    "account_verification_effective_columns": {
+      "rows": 700,
+      "sha256": "2ee25514a8c95777de855ce4a972109760c3ca8e31f43827a39307452886da3e"
+    },
+    "account_verification_effective_functions": {
+      "rows": 59,
+      "sha256": "0c47ea3add3f9b9c4d30dedbd76c31325541369e5d0399a845c37835f9ca0702"
+    },
+    "account_verification_effective_schemas": {
+      "rows": 2,
+      "sha256": "405de0b18dfe1a3ab2cf95bfb374a108aadf7402b458e072d69359c4b26dcd92"
+    },
+    "account_verification_effective_sequences": {
+      "rows": 9,
+      "sha256": "f466755b2d0615c9ac5da3debf1999b4bd2e572827e58561abce24b9c214d333"
+    },
+    "account_verification_effective_tables": {
+      "rows": 133,
+      "sha256": "e6fed79398bcd11a0ade33b75b91181f99efc78f4244d579d80ce7e15000022f"
+    },
+    "account_verification_memberships": {
+      "rows": 1,
+      "sha256": "7014200a35698e668f80deb5cdfbdb88f08165581271063ca8ab0f43754a2398"
+    },
+    "account_verification_role": {
+      "rows": 1,
+      "sha256": "19e9112cb66c47d0094b06cadd93441f61ea0aa18cfdf9deca3ed1e8741bc505"
+    },
+    "authority_dependencies": {
+      "rows": 19,
+      "sha256": "a6a14074a6afcae394a8e0c58239994d51a6e3be799083898637c15f497838da"
+    },
+    "authority_effective_columns": {
+      "rows": 1400,
+      "sha256": "f67463ce613927baf77aa8f612f5c94e6aa9a58ec385eaafb731e946cc8e30fe"
+    },
+    "authority_effective_functions": {
+      "rows": 118,
+      "sha256": "ec61ad99c2a6397761b16a47f07485c2de8810df7f7449122d6cdabf87e14731"
+    },
+    "authority_effective_schemas": {
+      "rows": 4,
+      "sha256": "b1c64338c5309830ea1c30fed9299288a2ab39feda8596cf0c7db1dc76277d44"
+    },
+    "authority_effective_sequences": {
+      "rows": 18,
+      "sha256": "9a689940ee5acfed8b28b11773be7ef04704c87adf176d27c09a87ed91ae9a3f"
+    },
+    "authority_effective_tables": {
+      "rows": 266,
+      "sha256": "c0611bed4cb13ca1b72563d0a00f6a301ea09f83cd3a0b5a0222040a518ba5a9"
+    },
+    "authority_memberships": {
+      "rows": 1,
+      "sha256": "aa5516814e024ed0e1bcb859391358f9f26e499118920e6c21e751f07c1ca4b6"
+    },
+    "authority_role": {
+      "rows": 1,
+      "sha256": "4ea45766c182d9eceb85f0d01b21edf3f3df65d2d1e1800eea5f483052395a5b"
+    },
+    "check_reader_dependencies": {
+      "rows": 2,
+      "sha256": "902e07f44033e654c01852176cbd9b67a99904997ddfb4efe917b90f3e34c79f"
+    },
+    "check_reader_effective_columns": {
+      "rows": 704,
+      "sha256": "d6eb82a1d5c9a16ee03abf39d5f6e8f7e30ce93bb0ab574f6acb1a18c91217f0"
+    },
+    "check_reader_effective_functions": {
+      "rows": 59,
+      "sha256": "99645c028cb7b0bce76ecefcfa2f65de90ade6b85eddf1f81d7ca4b0d71bd000"
+    },
+    "check_reader_effective_schemas": {
+      "rows": 2,
+      "sha256": "64be54bcec1f8afa6cd7c879f60de4094c4e86e76a54705da21ca94a4d6259a8"
+    },
+    "check_reader_effective_sequences": {
+      "rows": 9,
+      "sha256": "8603affb594d4b5956cf26fef2e31c1f354521e2f875028eada046e8feaa185e"
+    },
+    "check_reader_effective_tables": {
+      "rows": 140,
+      "sha256": "c38877f53ba984d3e2d38af4ca1114a227f4e2172e70fcf91ccb875a1bf4c4f0"
+    },
+    "check_reader_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "check_reader_role": {
+      "rows": 1,
+      "sha256": "72526ceedf6f7d9733f2d3d323a503c9e3dd5a6e33b5af32b34c7850185866c2"
+    },
+    "columns": {
+      "rows": 175,
+      "sha256": "9c268b770fbc452162f0b20568ca99e3f05c427ccce8bfed6bbca8a0da4cdd0c"
+    },
+    "command_dependencies": {
+      "rows": 60,
+      "sha256": "41fe7064e63ac0ca1c71030cb3baa7055bebe0e3cbb62502b65e6e5402c98fe3"
+    },
+    "command_effective_columns": {
+      "rows": 700,
+      "sha256": "738ac2ef49a02dbfaa939306136bd6f22aa096ddfbd0358f3c3e3645fa103f0b"
+    },
+    "command_effective_functions": {
+      "rows": 59,
+      "sha256": "1a9a34c8285b34a5acce8407cc35fa4edd41ee8dbb1ffb374a0d84b93882d01d"
+    },
+    "command_effective_schemas": {
+      "rows": 2,
+      "sha256": "063477e8c1c1a9766e331d04f9e3d8a05963b6b052abd898eaee1953b83433c9"
+    },
+    "command_effective_sequences": {
+      "rows": 9,
+      "sha256": "886420971abcdc91f7e13c19ae49dc34dc7097f9816249e6bb9dc3323d24d150"
+    },
+    "command_effective_tables": {
+      "rows": 133,
+      "sha256": "ca4458fc3ac39983a97c310d12e9d791643b08bb734948a3692b936e7ede1e87"
+    },
+    "command_memberships": {
+      "rows": 1,
+      "sha256": "fd41016be965c704c0061cb7f11fc260cf439c4a120894d65daf128db6e03e9e"
+    },
+    "command_role": {
+      "rows": 1,
+      "sha256": "d0eaff8d252869eacf45e8c844bed6787a7d31b7cf15221c69429dd8d5c873f1"
+    },
+    "constraints": {
+      "rows": 151,
+      "sha256": "648fdb3b07de4d1333c9190184273790e1feff616e410e5c78e49630df7f0024"
+    },
+    "default_privileges": {
+      "rows": 1,
+      "sha256": "2a3ef87e3dad4e6693b3400be9b49ee020cabad58257ec0c1774f4d5b4ec9ed3"
+    },
+    "effective_columns": {
+      "rows": 4200,
+      "sha256": "d359fdbf401259e308a91c4748b90532c4c7ea36c2a0c89093d4a31faa1f6474"
+    },
+    "effective_functions": {
+      "rows": 354,
+      "sha256": "d74f955540a5de6bd2fe1cc65f90b950f4f69da5221c177a555aee82d50787c7"
+    },
+    "effective_schemas": {
+      "rows": 12,
+      "sha256": "f136cffb060cff1ae0abc131e0078bc3d90817df1009acabdd2df3be298bf1ca"
+    },
+    "effective_sequences": {
+      "rows": 54,
+      "sha256": "2da85df381a92f9aa48309713eb7fb2f08b61299accc5c06d79cd30d97b8b0a6"
+    },
+    "effective_tables": {
+      "rows": 798,
+      "sha256": "9658773af098c9bcf9175140f4d17e08cb0ab34622bc01fcd2d07e7766ab03f8"
+    },
+    "enums": {
+      "rows": 38,
+      "sha256": "efb94af72df341a4bc235f743696a2ab62054cc622f6a3a453e524b39c128072"
+    },
+    "functions": {
+      "rows": 59,
+      "sha256": "e09f11526cd8acb5aaaaac5f35cc0d34f31a3bd05839c636330a8a6081ed7a49"
+    },
+    "identity_studies_owner_role": {
+      "rows": 1,
+      "sha256": "e9acd926783f7f76402a02c75f89e2ccad871ff4a932ea365ad8700f7dae156a"
+    },
+    "identity_studies_reader_runtime_role": {
+      "rows": 1,
+      "sha256": "0f195cebe773d80e3112f75930c8d79574e158f5c9ab9371b02dba8adf9f3822"
+    },
+    "identity_studies_setup_runtime_role": {
+      "rows": 1,
+      "sha256": "1b6a5b0eb9779ed277aa69f73e6bcefd0bfec866b3bdbc3ee2d16f666f1d58b5"
+    },
+    "identity_target_projection_owner_target_dependencies": {
+      "rows": 21,
+      "sha256": "73de9c7621d48a99e276d9fbbcd30316767dedace4b765842067229f2ea2fba7"
+    },
+    "identity_target_projection_owner_target_memberships": {
+      "rows": 1,
+      "sha256": "3b58c7002cf703639b5cf52a1ba4859e6fb9a37cb780d74bf4b4728a76710ccf"
+    },
+    "identity_target_projection_owner_target_role": {
+      "rows": 1,
+      "sha256": "d9eda7ebdc664014e54c2560f3e08785759b8b42ac474eebd0b82275071e927e"
+    },
+    "indexes": {
+      "rows": 33,
+      "sha256": "115525c2446300bd4c456a7eb4c388afe414b4bcaa82b44bd1fed5bdb2f37dc1"
+    },
+    "operator_dependencies": {
+      "rows": 13,
+      "sha256": "e907c9e00e1dfecb0fb1d53d765f8fde5bcf9b6bf8d557511d7c8843acbd3d04"
+    },
+    "operator_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "operator_role": {
+      "rows": 1,
+      "sha256": "4212baa7cb3a17da089cacc988564e475013c05862b32794660185058855313b"
+    },
+    "permission_seeds": {
+      "rows": 46,
+      "sha256": "ce477ea2120eec1b38dee2ea238e2e8e26af498dcfa96a75d4aa36285df6b4ba"
+    },
+    "policies": {
+      "rows": 60,
+      "sha256": "8cfdc4a961ffbf6363783d1bbddb208d5bf8ed0be0a13d6e262b56f97911a3c9"
+    },
+    "preferences_effective_columns": {
+      "rows": 704,
+      "sha256": "ac3fa05364b5b64e775873d7ad62591382b5486df73ac57b870f990f76d02678"
+    },
+    "preferences_effective_functions": {
+      "rows": 59,
+      "sha256": "3f5d41fb324087f418e22dd8198329b268980a7230a4e216a124b2963008c3e5"
+    },
+    "preferences_effective_schemas": {
+      "rows": 2,
+      "sha256": "1281c90eec3453f0cc374e166701bc2a9f54820f7b9fa06a367e3b1fe1aa40cf"
+    },
+    "preferences_effective_sequences": {
+      "rows": 9,
+      "sha256": "c4108c906d37c91c62d1918df27c2f5df5b79669614542cf304b768285ce514d"
+    },
+    "preferences_effective_tables": {
+      "rows": 140,
+      "sha256": "8f1a7b6cae481011ae3382ee0e7453b21f9dccc0be3c705f4217dcd978cd809b"
+    },
+    "preferences_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "preferences_role": {
+      "rows": 1,
+      "sha256": "25207ef15c693aa12476a51384054f02c77e9d9e98af3cce7bcf99d9795262af"
+    },
+    "projection_auth_effective_columns": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "projection_auth_effective_tables": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "projection_auth_schema_privileges": {
+      "rows": 4,
+      "sha256": "dd02d5042de78ba4f408df3cdb3aefd00ff41b5e25aea52df6998b2db312ff78"
+    },
+    "projection_dependencies": {
+      "rows": 25,
+      "sha256": "761e9ca53b3dcc32716b65462409355dd447d2abb38e9a6892b349f9aadc79b9"
+    },
+    "projection_effective_columns": {
+      "rows": 700,
+      "sha256": "a209cd52c07f2dd7a5a16db5acc5e43ac1d0e42b35cab678f4477eddb41293da"
+    },
+    "projection_effective_functions": {
+      "rows": 59,
+      "sha256": "985fa64b5e8d9a01531941c8e3646fd5a664283331810e36f0abc583ac333ba1"
+    },
+    "projection_effective_schemas": {
+      "rows": 2,
+      "sha256": "3327528c865e9ff102536c7ef8f18d393b1ac5bc52054970fe5d391e44cd54a1"
+    },
+    "projection_effective_sequences": {
+      "rows": 9,
+      "sha256": "6faaac5625b22a62f7b1edf3c4c93ce0ae03deb020f530f09abfc608123fff27"
+    },
+    "projection_effective_tables": {
+      "rows": 133,
+      "sha256": "2f7161f0e43536ad9336160f824eb948ef6f75db30087de1e1fe33a9de2e3cb8"
+    },
+    "projection_memberships": {
+      "rows": 1,
+      "sha256": "a4429904fc3c61f2e04c0b1f304324ae4376b3b51f2937d23be352d8b8d6954f"
+    },
+    "projection_role": {
+      "rows": 1,
+      "sha256": "b3ceddc8a420506cb102bc3f90a78130bb482cfb97cee369de0822871b4e1294"
+    },
+    "relations": {
+      "rows": 55,
+      "sha256": "c661ea4ad6ebc21610de66968c49d423b54c02b1960c2d7b3baf8e1bfcb52529"
+    },
+    "role_memberships": {
+      "rows": 7,
+      "sha256": "bb4811879ce5d66ea77d42621cbcf6095c64664557400d24d1b489bdb72fc613"
+    },
+    "roles": {
+      "rows": 6,
+      "sha256": "318e5d6782d233327a4282feb8d3de40e7f3701b27550e23f8dcefc4ad3d5ea5"
+    },
+    "schema": {
+      "rows": 1,
+      "sha256": "93ec5c96385be126b7f02e51687e43a3eb3302c42db3c009a45c7a2bf98ce5a8"
+    },
+    "sequences": {
+      "rows": 3,
+      "sha256": "17a2be8cd5b5bdd71377a96b212b38db0c5e89359d93258f1abb3a6aec2ec02a"
+    },
+    "target_effective_columns": {
+      "rows": 2800,
+      "sha256": "de4ed37b37af122155fff8324a87c787d856984e2414780889e2aa08d14690f4"
+    },
+    "target_effective_functions": {
+      "rows": 236,
+      "sha256": "1c4a72bd5bcf84cf37b1763503c1e2d9d2285f666a17c24f06dfcd3c54de945b"
+    },
+    "target_effective_schemas": {
+      "rows": 8,
+      "sha256": "e5c344fd1846c27963970409e137b3a490d3439ab20cc298af9bf8169d0bd535"
+    },
+    "target_effective_sequences": {
+      "rows": 36,
+      "sha256": "383fcd8544da05553c35ef3eae1217ac145eecc4f311220374ad32221d57f1e4"
+    },
+    "target_effective_tables": {
+      "rows": 532,
+      "sha256": "913b1e68e6974f9acdf4733f284ae98e035f947fb82909badb88d9cf8fe2504a"
+    },
+    "triggers": {
+      "rows": 31,
+      "sha256": "fec13b9e30ba497b3399fb30d121b71e9545bac97aa566e27c2d808b28866d98"
+    },
+    "types": {
+      "rows": 42,
+      "sha256": "f9ac201b3d549be29d94a31e859107708759e2fe956a760ed39a5e6b25274d88"
+    }
+  },
+  "migration_sha256": "f1666f0cebb236fdc90d2d305ea0e9d607c0c77dd0a8ce82be3c88ee6df4b0aa",
+  "predecessor_reference_sha256": "440d93b513ee0f19a6311cd628e2e67b0f72b28a36c836dcbbfbbadf8a5eb989"
+}
--- /dev/null
+++ b/services/access/identity-migrations/person-links-reference.json
@@ -0,0 +1,350 @@
+{
+  "catalog": {
+    "access_command_owner_target_dependencies": {
+      "rows": 3,
+      "sha256": "061d919a6bbcec1617110a3b57be5e615e8175a10c4f1c274925e394c6b7eb67"
+    },
+    "access_command_owner_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_command_owner_target_role": {
+      "rows": 1,
+      "sha256": "4f485b1a526e56f65f921c86fd7b55443deff71743cdf3b98dda8a0feee6d487"
+    },
+    "access_setup_target_reader_target_dependencies": {
+      "rows": 2,
+      "sha256": "5f9d4db692ee8ad4321fad67baf196cc5c2e3f4679488d25f3627040fa2d5290"
+    },
+    "access_setup_target_reader_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_setup_target_reader_target_role": {
+      "rows": 1,
+      "sha256": "b030aca1256b6d52c378ea4a4f4d2fa3e1ec32e6d4568269adef52b7ab7ac835"
+    },
+    "access_target_reader_target_dependencies": {
+      "rows": 3,
+      "sha256": "13527b38e516c0ab947cda4ac1755e5df2b9bc1944dbad62d7c13bed3e5cd7bd"
+    },
+    "access_target_reader_target_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "access_target_reader_target_role": {
+      "rows": 1,
+      "sha256": "077cf5d919556a83b16d4e273ec929c60355917b48a0a37371fccdd820b09ee2"
+    },
+    "account_verification_dependencies": {
+      "rows": 17,
+      "sha256": "04be38cd34dba2d62054660b409a75d03bf05a8ac137fb627f8742351c6f0dd8"
+    },
+    "account_verification_effective_columns": {
+      "rows": 644,
+      "sha256": "15e832dc7f877e744ef034e046238eba0389cec3bbe726b258a06252d891429a"
+    },
+    "account_verification_effective_functions": {
+      "rows": 56,
+      "sha256": "59d5036bfd6b331e8a7f9250bfb7b1ae4d968c0f034ab57b3bd7aacc7c8dbb24"
+    },
+    "account_verification_effective_schemas": {
+      "rows": 2,
+      "sha256": "405de0b18dfe1a3ab2cf95bfb374a108aadf7402b458e072d69359c4b26dcd92"
+    },
+    "account_verification_effective_sequences": {
+      "rows": 9,
+      "sha256": "f466755b2d0615c9ac5da3debf1999b4bd2e572827e58561abce24b9c214d333"
+    },
+    "account_verification_effective_tables": {
+      "rows": 119,
+      "sha256": "2c89dee076d3e96d51e0edb65cbcabe6244291d7099c225183b2c16c18b8c8fb"
+    },
+    "account_verification_memberships": {
+      "rows": 1,
+      "sha256": "7014200a35698e668f80deb5cdfbdb88f08165581271063ca8ab0f43754a2398"
+    },
+    "account_verification_role": {
+      "rows": 1,
+      "sha256": "19e9112cb66c47d0094b06cadd93441f61ea0aa18cfdf9deca3ed1e8741bc505"
+    },
+    "authority_dependencies": {
+      "rows": 19,
+      "sha256": "a6a14074a6afcae394a8e0c58239994d51a6e3be799083898637c15f497838da"
+    },
+    "authority_effective_columns": {
+      "rows": 1288,
+      "sha256": "63f4ede4523b35910e5b8d5dbe91a90f71fb09ace37574628facbf95e2a97894"
+    },
+    "authority_effective_functions": {
+      "rows": 112,
+      "sha256": "b0b1db1c95c1b968085cad14d54dfa2b13c7f0587d350b73a6a09120c548240a"
+    },
+    "authority_effective_schemas": {
+      "rows": 4,
+      "sha256": "b1c64338c5309830ea1c30fed9299288a2ab39feda8596cf0c7db1dc76277d44"
+    },
+    "authority_effective_sequences": {
+      "rows": 18,
+      "sha256": "9a689940ee5acfed8b28b11773be7ef04704c87adf176d27c09a87ed91ae9a3f"
+    },
+    "authority_effective_tables": {
+      "rows": 238,
+      "sha256": "c04d8c53647c82381c4337f0512847cc79fab06645d6cb5d8d491a0aa6097e7e"
+    },
+    "authority_memberships": {
+      "rows": 1,
+      "sha256": "aa5516814e024ed0e1bcb859391358f9f26e499118920e6c21e751f07c1ca4b6"
+    },
+    "authority_role": {
+      "rows": 1,
+      "sha256": "4ea45766c182d9eceb85f0d01b21edf3f3df65d2d1e1800eea5f483052395a5b"
+    },
+    "check_reader_dependencies": {
+      "rows": 2,
+      "sha256": "902e07f44033e654c01852176cbd9b67a99904997ddfb4efe917b90f3e34c79f"
+    },
+    "check_reader_effective_columns": {
+      "rows": 648,
+      "sha256": "caff04a09618c7a7df9dd71b69a76936d35dc6f8e3b75a32ede5ccb8a55ca657"
+    },
+    "check_reader_effective_functions": {
+      "rows": 56,
+      "sha256": "87e1872f2f3af0097c44aeacf3ab6938b6f5570050480d52ec7eba92fb86dcb5"
+    },
+    "check_reader_effective_schemas": {
+      "rows": 2,
+      "sha256": "64be54bcec1f8afa6cd7c879f60de4094c4e86e76a54705da21ca94a4d6259a8"
+    },
+    "check_reader_effective_sequences": {
+      "rows": 9,
+      "sha256": "8603affb594d4b5956cf26fef2e31c1f354521e2f875028eada046e8feaa185e"
+    },
+    "check_reader_effective_tables": {
+      "rows": 126,
+      "sha256": "c75fdd80a84cd3badc4b904b7b492a5fae596877f424011010dd973d6e5e1884"
+    },
+    "check_reader_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "check_reader_role": {
+      "rows": 1,
+      "sha256": "72526ceedf6f7d9733f2d3d323a503c9e3dd5a6e33b5af32b34c7850185866c2"
+    },
+    "columns": {
+      "rows": 161,
+      "sha256": "04ac5bcc7884a5ef72dc44fa19b82698e97562ee7fd8a1db6706f5c1222b1cdb"
+    },
+    "command_dependencies": {
+      "rows": 55,
+      "sha256": "9f457b614d84ae273244aff9723bd05dbc554c4a9a1fdb6d2dd00a87c03eb109"
+    },
+    "command_effective_columns": {
+      "rows": 644,
+      "sha256": "87a649f891678d6c10f4eec6fa1e7558a3bc871e75505d146938476ad075efb2"
+    },
+    "command_effective_functions": {
+      "rows": 56,
+      "sha256": "564b876485bc1b44b5b89dd3fde0f5d0777a7f0e2c60ec322672ea3b2a45e676"
+    },
+    "command_effective_schemas": {
+      "rows": 2,
+      "sha256": "063477e8c1c1a9766e331d04f9e3d8a05963b6b052abd898eaee1953b83433c9"
+    },
+    "command_effective_sequences": {
+      "rows": 9,
+      "sha256": "886420971abcdc91f7e13c19ae49dc34dc7097f9816249e6bb9dc3323d24d150"
+    },
+    "command_effective_tables": {
+      "rows": 119,
+      "sha256": "f5773f312f08a3b019649fe8aa41c484f6cfdf0d0d9493fae54f1c2b8079c6f0"
+    },
+    "command_memberships": {
+      "rows": 1,
+      "sha256": "fd41016be965c704c0061cb7f11fc260cf439c4a120894d65daf128db6e03e9e"
+    },
+    "command_role": {
+      "rows": 1,
+      "sha256": "d0eaff8d252869eacf45e8c844bed6787a7d31b7cf15221c69429dd8d5c873f1"
+    },
+    "constraints": {
+      "rows": 138,
+      "sha256": "14d94b879eeb08cc6b9a100102e9d48bc3a879fdc69d22bd496498053ea8bb00"
+    },
+    "default_privileges": {
+      "rows": 1,
+      "sha256": "2a3ef87e3dad4e6693b3400be9b49ee020cabad58257ec0c1774f4d5b4ec9ed3"
+    },
+    "effective_columns": {
+      "rows": 3864,
+      "sha256": "80d21eb2e17e68d141aea68a31c46ec60d475a7583c56f172b02f4d3946f7ba0"
+    },
+    "effective_functions": {
+      "rows": 336,
+      "sha256": "1be7e17d95d2329f8e339434aa9b3313b728ae4cd67b6e672c9ea00595ab8702"
+    },
+    "effective_schemas": {
+      "rows": 12,
+      "sha256": "f136cffb060cff1ae0abc131e0078bc3d90817df1009acabdd2df3be298bf1ca"
+    },
+    "effective_sequences": {
+      "rows": 54,
+      "sha256": "2da85df381a92f9aa48309713eb7fb2f08b61299accc5c06d79cd30d97b8b0a6"
+    },
+    "effective_tables": {
+      "rows": 714,
+      "sha256": "b39a6464219218674ce34af8bf67ff55b4a096fc9d3955681a7843e2ef1c360e"
+    },
+    "enums": {
+      "rows": 38,
+      "sha256": "efb94af72df341a4bc235f743696a2ab62054cc622f6a3a453e524b39c128072"
+    },
+    "functions": {
+      "rows": 56,
+      "sha256": "15bee4216d4ac9dc979e46828fc6edaaf2b133f7da14954fc4efef8032874394"
+    },
+    "identity_studies_owner_role": {
+      "rows": 1,
+      "sha256": "e9acd926783f7f76402a02c75f89e2ccad871ff4a932ea365ad8700f7dae156a"
+    },
+    "identity_studies_reader_runtime_role": {
+      "rows": 1,
+      "sha256": "0f195cebe773d80e3112f75930c8d79574e158f5c9ab9371b02dba8adf9f3822"
+    },
+    "identity_studies_setup_runtime_role": {
+      "rows": 1,
+      "sha256": "1b6a5b0eb9779ed277aa69f73e6bcefd0bfec866b3bdbc3ee2d16f666f1d58b5"
+    },
+    "identity_target_projection_owner_target_dependencies": {
+      "rows": 21,
+      "sha256": "73de9c7621d48a99e276d9fbbcd30316767dedace4b765842067229f2ea2fba7"
+    },
+    "identity_target_projection_owner_target_memberships": {
+      "rows": 1,
+      "sha256": "3b58c7002cf703639b5cf52a1ba4859e6fb9a37cb780d74bf4b4728a76710ccf"
+    },
+    "identity_target_projection_owner_target_role": {
+      "rows": 1,
+      "sha256": "d9eda7ebdc664014e54c2560f3e08785759b8b42ac474eebd0b82275071e927e"
+    },
+    "indexes": {
+      "rows": 31,
+      "sha256": "1b937b52742ca50bd5c1d3e045082d898c29b26e2b9ecca339f79f575e10b441"
+    },
+    "operator_dependencies": {
+      "rows": 13,
+      "sha256": "e907c9e00e1dfecb0fb1d53d765f8fde5bcf9b6bf8d557511d7c8843acbd3d04"
+    },
+    "operator_memberships": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "operator_role": {
+      "rows": 1,
+      "sha256": "4212baa7cb3a17da089cacc988564e475013c05862b32794660185058855313b"
+    },
+    "permission_seeds": {
+      "rows": 46,
+      "sha256": "ce477ea2120eec1b38dee2ea238e2e8e26af498dcfa96a75d4aa36285df6b4ba"
+    },
+    "policies": {
+      "rows": 56,
+      "sha256": "11c81630a3753e4140e7b239300d53b7c05dc06943f6cfe2e43504900ba57c16"
+    },
+    "projection_auth_effective_columns": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "projection_auth_effective_tables": {
+      "rows": 0,
+      "sha256": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"
+    },
+    "projection_auth_schema_privileges": {
+      "rows": 4,
+      "sha256": "dd02d5042de78ba4f408df3cdb3aefd00ff41b5e25aea52df6998b2db312ff78"
+    },
+    "projection_dependencies": {
+      "rows": 25,
+      "sha256": "761e9ca53b3dcc32716b65462409355dd447d2abb38e9a6892b349f9aadc79b9"
+    },
+    "projection_effective_columns": {
+      "rows": 644,
+      "sha256": "46a62c4af5928607aa86a5ca1049c82bf16e8d544d29f61e1114d48319570241"
+    },
+    "projection_effective_functions": {
+      "rows": 56,
+      "sha256": "97a6b75cfe96532e54e18ab706dc3b3152bdb6e253c09e6bcaa6f83f83c14d9b"
+    },
+    "projection_effective_schemas": {
+      "rows": 2,
+      "sha256": "3327528c865e9ff102536c7ef8f18d393b1ac5bc52054970fe5d391e44cd54a1"
+    },
+    "projection_effective_sequences": {
+      "rows": 9,
+      "sha256": "6faaac5625b22a62f7b1edf3c4c93ce0ae03deb020f530f09abfc608123fff27"
+    },
+    "projection_effective_tables": {
+      "rows": 119,
+      "sha256": "609cfab1e3817634599092e88d154235b03e4ed257beccbb6200aadd64b7ff03"
+    },
+    "projection_memberships": {
+      "rows": 1,
+      "sha256": "a4429904fc3c61f2e04c0b1f304324ae4376b3b51f2937d23be352d8b8d6954f"
+    },
+    "projection_role": {
+      "rows": 1,
+      "sha256": "b3ceddc8a420506cb102bc3f90a78130bb482cfb97cee369de0822871b4e1294"
+    },
+    "relations": {
+      "rows": 51,
+      "sha256": "43fa39f3f760922c124b9b2c32a23d253f77de85f9f27b105477ad6dae5bdd8e"
+    },
+    "role_memberships": {
+      "rows": 7,
+      "sha256": "bb4811879ce5d66ea77d42621cbcf6095c64664557400d24d1b489bdb72fc613"
+    },
+    "roles": {
+      "rows": 6,
+      "sha256": "318e5d6782d233327a4282feb8d3de40e7f3701b27550e23f8dcefc4ad3d5ea5"
+    },
+    "schema": {
+      "rows": 1,
+      "sha256": "b55d932447b4177f38c3dfa84adabd491290f9136e4e84fe85adec1e579bbdb9"
+    },
+    "sequences": {
+      "rows": 3,
+      "sha256": "17a2be8cd5b5bdd71377a96b212b38db0c5e89359d93258f1abb3a6aec2ec02a"
+    },
+    "target_effective_columns": {
+      "rows": 2576,
+      "sha256": "bb45e6ce61f96ec97959c3135ba4ed61b40d57f23ddd71b3cb7a72b89e397550"
+    },
+    "target_effective_functions": {
+      "rows": 224,
+      "sha256": "3ada16e5a14e82943b8cbe696c63c97ce969dc7b878f07656733167ccda3e9b5"
+    },
+    "target_effective_schemas": {
+      "rows": 8,
+      "sha256": "e5c344fd1846c27963970409e137b3a490d3439ab20cc298af9bf8169d0bd535"
+    },
+    "target_effective_sequences": {
+      "rows": 36,
+      "sha256": "383fcd8544da05553c35ef3eae1217ac145eecc4f311220374ad32221d57f1e4"
+    },
+    "target_effective_tables": {
+      "rows": 476,
+      "sha256": "d2102e6dfb330dc88f72916401607ea1eaf78dfe09aa553bb0664a6e0450da98"
+    },
+    "triggers": {
+      "rows": 30,
+      "sha256": "7b0d2e23571e258c7a87391cb6ed617b55acab21c9fc5542bc170ca6d4012cf0"
+    },
+    "types": {
+      "rows": 38,
+      "sha256": "aff42d041cf91b607903fb32e3f278cfb8c609b2452594dd851d9a6878f4611c"
+    }
+  },
+  "migration_sha256": "ac99048ae97a15755909c7aba21b7092fb16c6684345bf7f2002035bb0e4babf",
+  "predecessor_reference_sha256": "87a95ea22f9d2314fc81eaf7ac9f9f1150b1ee169d83078900d37fb9235b2f6d"
+}
--- /dev/null
+++ b/services/access/identity-migrations/versions/0022_person_links.py
@@ -0,0 +1,336 @@
+"""Independent person identity and permanent verified account/person links."""
+from alembic import op
+
+revision='identity_0022'
+down_revision='identity_0021'
+branch_labels=None
+depends_on=None
+
+SQL=r'''
+ALTER TABLE identity.operator_authorities DROP CONSTRAINT operator_authorities_check;
+ALTER TABLE identity.operator_authorities ADD CONSTRAINT operator_authorities_check CHECK
+ ((scope_kind='platform' AND org_id IS NULL AND command IN ('actor.register_system','account_actor.ensure','person.create','account.link_person'))
+ OR (scope_kind='organization' AND org_id IS NOT NULL AND command IN ('membership.join','membership.retire','membership.join_owner')));
+ALTER TABLE identity.operator_authorities DROP CONSTRAINT operator_authorities_check1;
+ALTER TABLE identity.operator_authorities ADD CONSTRAINT operator_authorities_check1 CHECK
+ (command NOT IN ('actor.register_system','person.create') OR target_account_id IS NULL);
+CREATE FUNCTION identity.person_executor(p_command text,p_account uuid) RETURNS uuid
+LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+ SELECT executor_actor_id FROM identity.current_operator_authority(p_command,'platform',NULL,p_account)
+ WHERE p_command IN ('person.create','account.link_person')
+$f$;
+CREATE TABLE identity.person(
+ id uuid PRIMARY KEY CHECK(id<>'00000000-0000-0000-0000-000000000000'),
+ revision bigint NOT NULL DEFAULT 1 CHECK(revision=1),
+ created_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ updated_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ created_at timestamptz NOT NULL DEFAULT statement_timestamp(),
+ updated_at timestamptz NOT NULL DEFAULT statement_timestamp());
+ALTER TABLE identity.account_actor ADD CONSTRAINT account_actor_person_reference UNIQUE(account_id,actor_id);
+CREATE TABLE identity.account_person(
+ account_id uuid PRIMARY KEY REFERENCES identity.account_actor(account_id) ON DELETE RESTRICT,
+ person_id uuid NOT NULL REFERENCES identity.person(id) ON DELETE RESTRICT,
+ actor_id uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ revision bigint NOT NULL DEFAULT 1 CHECK(revision=1),
+ FOREIGN KEY(account_id,actor_id) REFERENCES identity.account_actor(account_id,actor_id) ON DELETE RESTRICT,
+ evidence_ref text NOT NULL CHECK(evidence_ref COLLATE "C" ~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$' AND position('://' in evidence_ref)=0),
+ created_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ updated_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ created_at timestamptz NOT NULL DEFAULT statement_timestamp(),
+ updated_at timestamptz NOT NULL DEFAULT statement_timestamp());
+CREATE FUNCTION identity.guard_person_identity() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid;
+BEGIN
+ IF TG_OP<>'INSERT' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='identity_person_history_retained'; END IF;
+ IF TG_TABLE_NAME='person' THEN executor:=identity.person_executor('person.create',NULL);
+ ELSE
+  executor:=identity.person_executor('account.link_person',NEW.account_id);
+  IF NOT EXISTS(SELECT 1 FROM identity.account_actor m WHERE m.account_id=NEW.account_id AND m.actor_id=NEW.actor_id AND m.actor_kind='account') THEN
+   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='identity_person_actor_mismatch'; END IF;
+ END IF;
+ IF current_user<>'identity_command_owner' OR executor IS NULL THEN
+  RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_person_owner_required'; END IF;
+ NEW.revision:=1;NEW.created_by:=executor;NEW.updated_by:=executor;
+ NEW.created_at:=statement_timestamp();NEW.updated_at:=NEW.created_at;RETURN NEW;
+END $f$;
+CREATE TRIGGER person_guard BEFORE INSERT OR UPDATE OR DELETE ON identity.person FOR EACH ROW EXECUTE FUNCTION identity.guard_person_identity();
+CREATE TRIGGER person_retention BEFORE TRUNCATE ON identity.person FOR EACH STATEMENT EXECUTE FUNCTION identity.guard_person_identity();
+CREATE TRIGGER account_person_guard BEFORE INSERT OR UPDATE OR DELETE ON identity.account_person FOR EACH ROW EXECUTE FUNCTION identity.guard_person_identity();
+CREATE TRIGGER account_person_retention BEFORE TRUNCATE ON identity.account_person FOR EACH STATEMENT EXECUTE FUNCTION identity.guard_person_identity();
+ALTER TABLE identity.person ENABLE ROW LEVEL SECURITY;
+ALTER TABLE identity.person FORCE ROW LEVEL SECURITY;
+ALTER TABLE identity.account_person ENABLE ROW LEVEL SECURITY;
+ALTER TABLE identity.account_person FORCE ROW LEVEL SECURITY;
+CREATE POLICY migration_inspection ON identity.person FOR SELECT TO identity_migrator USING(true);
+CREATE POLICY migration_inspection ON identity.account_person FOR SELECT TO identity_migrator USING(true);
+CREATE POLICY person_commands ON identity.person TO identity_command_owner
+ USING(identity.person_executor('person.create',NULL) IS NOT NULL OR identity.person_link_creation_executor() IS NOT NULL)
+ WITH CHECK(identity.person_executor('person.create',NULL) IS NOT NULL);
+CREATE POLICY person_links ON identity.account_person TO identity_command_owner
+ USING(identity.person_executor('account.link_person',account_id) IS NOT NULL)
+ WITH CHECK(identity.person_executor('account.link_person',account_id) IS NOT NULL);
+CREATE POLICY person_projection ON identity.account_person FOR SELECT TO identity_account_projection_owner
+ USING(current_setting('app.context_kind',true)='user' AND account_id::text=lower(current_setting('app.account_id',true)));
+GRANT SELECT,INSERT ON identity.person,identity.account_person TO identity_command_owner;
+GRANT SELECT(account_id,person_id,actor_id,revision) ON identity.account_person TO identity_account_projection_owner;
+CREATE FUNCTION identity.person_account_profile(p_account uuid) RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER
+ SET search_path=pg_catalog,pg_temp AS $f$
+ SELECT EXISTS(SELECT 1 FROM identity.users u WHERE u.id=p_account AND u.deleted_at IS NULL AND u.is_system IS NOT TRUE
+ AND u.actor_key IS NULL AND identity.person_executor('account.link_person',p_account) IS NOT NULL)
+$f$;
+CREATE POLICY person_link_verification ON identity.users FOR SELECT TO identity_account_verification_owner
+ USING(identity.person_executor('account.link_person',id) IS NOT NULL);
+CREATE FUNCTION identity.current_account_person() RETURNS TABLE(account_id uuid,actor_id uuid,person_id uuid,revision bigint)
+ LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+ SELECT a.account_id,a.actor_id,m.person_id,m.revision FROM identity.current_account_actor() a
+ LEFT JOIN identity.account_person m ON m.account_id=a.account_id AND m.actor_id=a.actor_id
+$f$;
+ALTER TABLE identity.operation_outcome DROP CONSTRAINT operation_outcome_command_type_check;
+ALTER TABLE identity.operation_outcome ADD CONSTRAINT operation_outcome_command_type_check CHECK(command_type IN
+ ('actor.register_system','account_actor.ensure','membership.retire','membership.join','person.create','account.link_person'));
+ALTER TABLE identity.operation_outcome DROP CONSTRAINT operation_outcome_check1;
+ALTER TABLE identity.operation_outcome ADD CONSTRAINT operation_outcome_check1 CHECK(initiator_actor_id IS NULL AND
+ ((command_type IN ('actor.register_system','account_actor.ensure','person.create','account.link_person') AND scope_kind='platform')
+ OR (command_type IN ('membership.retire','membership.join') AND scope_kind='organization')));
+ALTER TABLE identity.business_event DROP CONSTRAINT business_event_event_type_check;
+ALTER TABLE identity.business_event ADD CONSTRAINT business_event_event_type_check CHECK(event_type IN
+ ('identity.actor_registered','identity.account_actor_ensured','identity.membership_retired','identity.membership_joined','identity.person_created','identity.account_person_linked'));
+ALTER TABLE identity.business_event DROP CONSTRAINT business_event_check1;
+ALTER TABLE identity.business_event ADD CONSTRAINT business_event_check1 CHECK(initiator_actor_id IS NULL AND
+ ((event_type IN ('identity.actor_registered','identity.account_actor_ensured','identity.person_created','identity.account_person_linked') AND scope_kind='platform')
+ OR (event_type IN ('identity.membership_retired','identity.membership_joined') AND scope_kind='organization')));
+CREATE POLICY person_outcomes ON identity.operation_outcome TO identity_command_owner
+ USING(command_type IN ('person.create','account.link_person') AND scope_kind='platform'
+ AND executor_actor_id=identity.person_executor(command_type,(result->'target'->>'account_id')::uuid))
+ WITH CHECK(command_type IN ('person.create','account.link_person') AND scope_kind='platform'
+ AND executor_actor_id=identity.person_executor(command_type,(result->'target'->>'account_id')::uuid));
+CREATE POLICY person_events ON identity.business_event TO identity_command_owner
+ USING(event_type IN ('identity.person_created','identity.account_person_linked') AND scope_kind='platform'
+ AND executor_actor_id=identity.person_executor(CASE event_type WHEN 'identity.person_created' THEN 'person.create' ELSE 'account.link_person' END,(target->>'account_id')::uuid))
+ WITH CHECK(event_type IN ('identity.person_created','identity.account_person_linked') AND scope_kind='platform'
+ AND executor_actor_id=identity.person_executor(CASE event_type WHEN 'identity.person_created' THEN 'person.create' ELSE 'account.link_person' END,(target->>'account_id')::uuid));
+'''
+# Called only after exact person command authority has been established. It discloses
+# no person catalogue, merely permits validating an explicit target under that authority.
+CREATION_EXECUTOR=r'''
+CREATE FUNCTION identity.person_link_creation_executor() RETURNS uuid LANGUAGE sql STABLE SECURITY DEFINER
+ SET search_path=pg_catalog,pg_temp AS $f$
+ SELECT p.executor_actor_id FROM identity.operator_principals p JOIN identity.operator_authorities a USING(database_login)
+ WHERE p.database_login=session_user AND p.enabled AND a.enabled AND a.command='account.link_person'
+ AND a.scope_kind='platform' AND a.application_id IS NULL ORDER BY a.id LIMIT 1
+$f$;
+'''
+
+EVIDENCE_BRANCH=r'''
+ IF TG_OP='INSERT' AND (coalesce(to_jsonb(NEW)->>'command_type','') IN ('person.create','account.link_person')
+ OR coalesce(to_jsonb(NEW)->>'event_type','') IN ('identity.person_created','identity.account_person_linked')) THEN
+  IF TG_TABLE_NAME='operation_outcome' THEN
+   IF current_user<>'identity_command_owner' OR NEW.executor_actor_id IS DISTINCT FROM
+    identity.person_executor(NEW.command_type,(NEW.result->'target'->>'account_id')::uuid) THEN
+    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_person_owner_required'; END IF;
+   IF NEW.command_version<>1 OR NEW.result_version<>1 OR NEW.scope_kind<>'platform' OR NEW.scope_id IS NOT NULL
+    OR NEW.result->>'revision' IS DISTINCT FROM '1' OR NEW.result->>'disposition' IS NULL
+    OR NEW.result->>'disposition' NOT IN ('created','unchanged')
+    OR (NEW.result->>'disposition'='created') IS DISTINCT FROM (NEW.result->>'event_id' IS NOT NULL)
+    OR (NEW.result->>'event_id')::uuid='00000000-0000-0000-0000-000000000000'::uuid
+    OR NEW.result IS DISTINCT FROM jsonb_build_object('target',NEW.result->'target','disposition',NEW.result->>'disposition','revision','1','event_id',NEW.result->'event_id')
+    OR (NEW.command_type='person.create' AND NOT EXISTS(SELECT 1 FROM identity.person p WHERE p.id=(NEW.result->'target'->>'person_id')::uuid
+      AND NEW.result->'target'=jsonb_build_object('person_id',p.id)))
+    OR (NEW.command_type='account.link_person' AND NOT EXISTS(SELECT 1 FROM identity.account_person m
+      WHERE m.account_id=(NEW.result->'target'->>'account_id')::uuid AND NEW.result->'target'=jsonb_build_object('account_id',m.account_id,'person_id',m.person_id,'actor_id',m.actor_id))) THEN
+    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='identity_person_result_invalid'; END IF;
+   NEW.committed_at:=statement_timestamp();
+  ELSE
+   SELECT * INTO o FROM identity.operation_outcome WHERE id=NEW.outcome_id;
+   IF current_user<>'identity_command_owner' OR o.id IS NULL OR o.command_type NOT IN ('person.create','account.link_person')
+    OR NEW.executor_actor_id IS DISTINCT FROM identity.person_executor(o.command_type,(NEW.target->>'account_id')::uuid)
+    OR NEW.event_type IS DISTINCT FROM (CASE o.command_type WHEN 'person.create' THEN 'identity.person_created' ELSE 'identity.account_person_linked' END)
+    OR NEW.event_version<>1 OR NEW.scope_kind IS DISTINCT FROM o.scope_kind OR NEW.scope_id IS DISTINCT FROM o.scope_id
+    OR NEW.executor_actor_id IS DISTINCT FROM o.executor_actor_id OR NEW.initiator_actor_id IS DISTINCT FROM o.initiator_actor_id
+    OR NEW.event_id IS DISTINCT FROM (o.result->>'event_id')::uuid OR o.result->>'disposition'<>'created'
+    OR NEW.target IS DISTINCT FROM o.result->'target'
+    OR NEW.target_key IS DISTINCT FROM (CASE o.command_type WHEN 'person.create' THEN NEW.target->>'person_id' ELSE NEW.target->>'account_id' END)
+    OR NEW.transition IS DISTINCT FROM jsonb_build_object('before',NULL,'after',jsonb_build_object('revision','1'))
+    OR (o.command_type='account.link_person' AND (NEW.evidence_ref IS NULL OR NOT EXISTS(SELECT 1 FROM identity.account_person m
+      WHERE m.account_id=(NEW.target->>'account_id')::uuid AND m.evidence_ref=NEW.evidence_ref))) THEN
+    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='identity_person_event_invalid'; END IF;
+   NEW.created_at:=o.committed_at;
+  END IF;RETURN NEW;
+ END IF;
+'''
+
+# One fixed SQL function per command; shared source construction keeps their lock,
+# replay and compact evidence logic identical without adding a runtime engine.
+def command_sql(link):
+    name='account.link_person' if link else 'person.create'
+    function='link_person' if link else 'create_person'
+    params='p_account uuid,p_person uuid,p_actor uuid,p_revision bigint,' if link else 'p_person uuid,'
+    target="jsonb_build_object('account_id',p_account,'person_id',p_person,'actor_id',p_actor)" if link else "jsonb_build_object('person_id',p_person)"
+    payload=("',\"payload\":{\"account_id\":'||to_json(p_account::text)::text||',\"actor_id\":'||to_json(p_actor::text)::text||CASE WHEN p_revision IS NULL THEN ',\"expected_absent\":true' ELSE ',\"expected_revision\":'||to_json(p_revision::text)::text END||',\"person_id\":'||to_json(p_person::text)::text||'}'" if link else "',\"payload\":{\"expected_absent\":true,\"person_id\":'||to_json(p_person::text)::text||'}'")
+    validation="""
+ IF p_account IS NULL OR p_account='00000000-0000-0000-0000-000000000000'::uuid
+ OR p_actor IS NULL OR p_actor='00000000-0000-0000-0000-000000000000'::uuid
+ OR (p_revision IS NOT NULL AND p_revision<=0) OR p_evidence IS NULL THEN
+ RAISE EXCEPTION USING ERRCODE='IC005',MESSAGE='identity_command_invalid'; END IF;
+""" if link else ''
+    observe="""
+ observed:=clock_timestamp();
+ IF NOT identity.verify_person_account(p_account) THEN
+ RAISE EXCEPTION USING ERRCODE='IC003',MESSAGE='identity_account_ineligible'; END IF;
+""" if link else ''
+    state="""
+ PERFORM pg_advisory_xact_lock(identity.command_lock('identity:account-actor:v1:'||p_account::text));
+ IF clock_timestamp()-observed>interval '5 seconds' THEN
+ RAISE EXCEPTION USING ERRCODE='IC004',MESSAGE='identity_verification_unavailable'; END IF;
+ IF NOT identity.person_account_profile(p_account) OR NOT EXISTS(SELECT 1 FROM identity.account_actor a
+ WHERE a.account_id=p_account AND a.actor_id=p_actor AND a.actor_kind='account')
+ OR NOT EXISTS(SELECT 1 FROM identity.person p WHERE p.id=p_person) THEN
+ RAISE EXCEPTION USING ERRCODE='IC003',MESSAGE='identity_mapping_conflict'; END IF;
+ SELECT * INTO mapping FROM identity.account_person m WHERE m.account_id=p_account;
+ IF FOUND THEN
+  IF mapping.person_id<>p_person OR mapping.actor_id<>p_actor OR (p_revision IS NOT NULL AND p_revision<>mapping.revision) THEN
+  RAISE EXCEPTION USING ERRCODE='IC003',MESSAGE='identity_mapping_conflict'; END IF;
+  disposition:='unchanged';
+ ELSE
+  IF p_revision IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='IC003',MESSAGE='identity_expected_state_conflict'; END IF;
+  INSERT INTO identity.account_person(account_id,person_id,actor_id,evidence_ref,created_by,updated_by)
+  VALUES(p_account,p_person,p_actor,p_evidence,executor,executor);
+  disposition:='created';event_id:=gen_random_uuid();
+ END IF;
+""" if link else """
+ PERFORM pg_advisory_xact_lock(identity.command_lock('identity:person-id:v1:'||p_person::text));
+ IF EXISTS(SELECT 1 FROM identity.person p WHERE p.id=p_person) THEN disposition:='unchanged';
+ ELSE
+ INSERT INTO identity.person(id,created_by,updated_by) VALUES(p_person,executor,executor);
+ disposition:='created';event_id:=gen_random_uuid();END IF;
+"""
+    account='p_account' if link else 'NULL'
+    event='identity.account_person_linked' if link else 'identity.person_created'
+    key='p_account' if link else 'p_person'
+    return r'''
+CREATE FUNCTION identity.FUNCTION(p_operation uuid,PARAMSp_reason text,p_evidence text,p_canonical bytea)
+RETURNS TABLE(result jsonb,command_version integer,result_version integer,committed_at timestamptz)
+LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid;canonical text;lock_document text;saved identity.operation_outcome;mapping identity.account_person;
+ outcome_id uuid;event_id uuid;response jsonb;disposition text;observed timestamptz;
+BEGIN
+ IF current_setting('transaction_isolation')<>'read committed' OR p_operation IS NULL
+ OR p_operation='00000000-0000-0000-0000-000000000000'::uuid OR p_person IS NULL
+ OR p_person='00000000-0000-0000-0000-000000000000'::uuid OR p_reason IS NULL
+ OR p_reason NOT IN ('initial_setup','synthetic_fixture','identity_adoption','access_change','setup_correction')
+ OR (p_evidence IS NOT NULL AND (p_evidence COLLATE "C" !~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$' OR position('://' in p_evidence)>0)) THEN
+ RAISE EXCEPTION USING ERRCODE='IC005',MESSAGE='identity_command_invalid'; END IF;
+VALIDATION
+ canonical:='{"command":"COMMAND","evidence_ref":'||coalesce(to_json(p_evidence)::text,'null')||',"operation_id":'||to_json(p_operation::text)::text||
+ PAYLOAD||',"reason_code":'||to_json(p_reason)::text||',"schema_version":1,"scope":{"kind":"platform"}}';
+ IF p_canonical IS DISTINCT FROM convert_to(canonical,'UTF8') THEN
+ RAISE EXCEPTION USING ERRCODE='IC005',MESSAGE='identity_command_invalid'; END IF;
+ executor:=identity.person_executor('COMMAND',ACCOUNT);
+ IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='IC002',MESSAGE='identity_command_denied'; END IF;
+OBSERVE
+ lock_document:='{"caller_id":'||to_json(executor::text)::text||',"caller_kind":"actor","command_type":"COMMAND","lock_version":1,"operation_id":'||
+ to_json(p_operation::text)::text||',"owner_schema":"identity","scope_id":null,"scope_kind":"platform"}';
+ BEGIN PERFORM pg_advisory_xact_lock(identity.command_lock(lock_document));
+ EXCEPTION WHEN lock_not_available THEN RAISE EXCEPTION USING ERRCODE='IC001',MESSAGE='identity_operation_busy';END;
+ PERFORM pg_advisory_xact_lock(identity.command_lock('identity:operator-authority:v1:'||session_user::text));
+ IF executor IS DISTINCT FROM identity.person_executor('COMMAND',ACCOUNT) THEN
+ RAISE EXCEPTION USING ERRCODE='IC002',MESSAGE='identity_command_denied';END IF;
+ SELECT * INTO saved FROM identity.operation_outcome o WHERE o.scope_kind='platform' AND o.scope_id IS NULL
+ AND o.executor_actor_id=executor AND o.command_type='COMMAND' AND o.operation_id=p_operation;
+ IF FOUND THEN
+ IF saved.command_version<>1 OR saved.result_version<>1 OR saved.fingerprint_version<>1
+ OR saved.fingerprint_algorithm<>'sha256' OR saved.fingerprint_key_id IS NOT NULL THEN
+ RAISE EXCEPTION USING ERRCODE='IC004',MESSAGE='identity_verification_unavailable'; END IF;
+ IF saved.fingerprint<>sha256(p_canonical) THEN RAISE EXCEPTION USING ERRCODE='IC003',MESSAGE='identity_operation_conflict'; END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;RETURN;END IF;
+STATE
+ outcome_id:=gen_random_uuid();response:=jsonb_build_object('target',TARGET,'disposition',disposition,'revision','1','event_id',event_id);
+ INSERT INTO identity.operation_outcome(id,scope_kind,scope_id,executor_actor_id,command_type,operation_id,command_version,
+ fingerprint_version,fingerprint_algorithm,fingerprint_key_id,fingerprint,result_version,result,initiator_actor_id)
+ VALUES(outcome_id,'platform',NULL,executor,'COMMAND',p_operation,1,1,'sha256',NULL,sha256(p_canonical),1,response,NULL) RETURNING * INTO saved;
+ IF event_id IS NOT NULL THEN
+ INSERT INTO identity.business_event(event_id,event_type,event_version,scope_kind,scope_id,executor_actor_id,initiator_actor_id,
+ outcome_id,target_key,target,transition,reason_code,evidence_ref)
+ VALUES(event_id,'EVENT',1,'platform',NULL,executor,NULL,outcome_id,KEY::text,TARGET,
+ jsonb_build_object('before',NULL,'after',jsonb_build_object('revision','1')),p_reason,p_evidence);END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;
+END $f$;
+'''.replace('FUNCTION(',function+'(',1).replace('PARAMS',params).replace('COMMAND',name).replace('ACCOUNT',account).replace('VALIDATION',validation).replace('OBSERVE',observe).replace('PAYLOAD',payload).replace('STATE',state).replace('TARGET',target).replace('EVENT',event).replace('KEY::',key+'::')
+
+OUTCOME=r'''
+CREATE FUNCTION identity.person_command_outcome(p_command text,p_operation uuid,p_person uuid,p_account uuid)
+RETURNS TABLE(result jsonb,command_version integer,result_version integer,committed_at timestamptz)
+LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid;saved identity.operation_outcome;lock_document text;
+BEGIN
+ IF current_setting('transaction_isolation')<>'read committed' OR p_command IS NULL OR p_command NOT IN ('person.create','account.link_person')
+ OR p_operation IS NULL OR p_operation='00000000-0000-0000-0000-000000000000' OR p_person IS NULL
+ OR p_person='00000000-0000-0000-0000-000000000000'
+ OR (p_command='person.create' AND p_account IS NOT NULL)
+ OR (p_command='account.link_person' AND (p_account IS NULL OR p_account='00000000-0000-0000-0000-000000000000')) THEN
+ RAISE EXCEPTION USING ERRCODE='IC005',MESSAGE='identity_command_invalid';END IF;
+ executor:=identity.person_executor(p_command,p_account);
+ IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='IC002',MESSAGE='identity_command_denied';END IF;
+ lock_document:='{"caller_id":'||to_json(executor::text)::text||',"caller_kind":"actor","command_type":'||to_json(p_command)::text||',"lock_version":1,"operation_id":'||
+ to_json(p_operation::text)::text||',"owner_schema":"identity","scope_id":null,"scope_kind":"platform"}';
+ BEGIN PERFORM pg_advisory_xact_lock(identity.command_lock(lock_document));
+ EXCEPTION WHEN lock_not_available THEN RAISE EXCEPTION USING ERRCODE='IC001',MESSAGE='identity_operation_busy';END;
+ PERFORM pg_advisory_xact_lock(identity.command_lock('identity:operator-authority:v1:'||session_user::text));
+ IF executor IS DISTINCT FROM identity.person_executor(p_command,p_account) THEN
+ RAISE EXCEPTION USING ERRCODE='IC002',MESSAGE='identity_command_denied';END IF;
+ SELECT * INTO saved FROM identity.operation_outcome o WHERE o.scope_kind='platform' AND o.scope_id IS NULL
+ AND o.executor_actor_id=executor AND o.command_type=p_command AND o.operation_id=p_operation
+ AND o.result->'target'->>'person_id'=p_person::text
+ AND (p_command='person.create' OR o.result->'target'->>'account_id'=p_account::text);
+ IF NOT FOUND THEN RETURN;END IF;
+ IF saved.command_version<>1 OR saved.result_version<>1 OR saved.fingerprint_version<>1
+ OR saved.fingerprint_algorithm<>'sha256' OR saved.fingerprint_key_id IS NOT NULL THEN
+ RAISE EXCEPTION USING ERRCODE='IC004',MESSAGE='identity_verification_unavailable';END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;
+END $f$;
+'''
+
+def upgrade():
+    from identity_baseline import verify_catalog
+    from studies_migration_support import strip_acl,transfer_functions
+    connection=op.get_bind()
+    verify_catalog(connection,'studies_setup')
+    # Extend the authenticated allowlist in place, retaining all original role/target checks.
+    connection.exec_driver_sql('GRANT CREATE ON SCHEMA identity TO identity_operator_authority_owner')
+    connection.exec_driver_sql('SET LOCAL ROLE identity_operator_authority_owner')
+    definition=connection.exec_driver_sql("SELECT pg_get_functiondef('identity.current_operator_authority(text,text,uuid,uuid)'::regprocedure)").scalar_one()
+    definition=definition.replace("$1 = 'actor.register_system'","$1 IN ('actor.register_system','person.create')").replace("$1 = 'account_actor.ensure'","$1 IN ('account_actor.ensure','account.link_person')")
+    connection.exec_driver_sql(definition,execution_options={'no_parameters':True})
+    connection.exec_driver_sql('RESET ROLE')
+    connection.exec_driver_sql('REVOKE CREATE ON SCHEMA identity FROM identity_operator_authority_owner')
+    connection.exec_driver_sql(CREATION_EXECUTOR,execution_options={'no_parameters':True})
+    connection.exec_driver_sql(SQL,execution_options={'no_parameters':True})
+    # The verified predecessor pins the guard. Insert one bounded family branch;
+    # immutable UPDATE/DELETE/TRUNCATE handling and other commands remain intact.
+    definition=connection.exec_driver_sql("SELECT pg_get_functiondef('identity.guard_command_evidence()'::regprocedure)").scalar_one()
+    connection.exec_driver_sql(definition.replace('BEGIN\n','BEGIN\n'+EVIDENCE_BRANCH,1),execution_options={'no_parameters':True})
+    definition=connection.exec_driver_sql("SELECT pg_get_functiondef('identity.verify_account_actor_account(uuid)'::regprocedure)").scalar_one()
+    definition=definition.replace('verify_account_actor_account','verify_person_account').replace('identity.account_actor_executor(p_account)',"identity.person_executor('account.link_person',p_account)").replace('identity.account_actor_profile(p_account)','identity.person_account_profile(p_account)')
+    connection.exec_driver_sql(definition,execution_options={'no_parameters':True})
+    connection.exec_driver_sql(command_sql(False)+command_sql(True)+OUTCOME,execution_options={'no_parameters':True})
+    routines=('person_executor','person_link_creation_executor','guard_person_identity','person_account_profile','verify_person_account','current_account_person','create_person','link_person','person_command_outcome')
+    strip_acl(connection,'identity',routines)
+    # Remove inherited broad table defaults before granting the fixed owner seams.
+    for table in ('person','account_person'):
+        rows=connection.exec_driver_sql("SELECT DISTINCT CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(a.grantee)) END FROM pg_class c CROSS JOIN LATERAL aclexplode(c.relacl) a WHERE c.oid='identity."+table+"'::regclass AND a.grantee<>c.relowner").scalars().all()
+        for role in rows:connection.exec_driver_sql('REVOKE ALL ON identity.'+table+' FROM '+role)
+    connection.exec_driver_sql('''
+GRANT SELECT,INSERT ON identity.person,identity.account_person TO identity_command_owner;
+GRANT SELECT(account_id,person_id,actor_id,revision) ON identity.account_person TO identity_account_projection_owner;
+GRANT EXECUTE ON FUNCTION identity.person_executor(text,uuid) TO identity_command_owner,identity_account_verification_owner;
+GRANT EXECUTE ON FUNCTION identity.person_link_creation_executor() TO identity_command_owner;
+GRANT EXECUTE ON FUNCTION identity.person_account_profile(uuid),identity.verify_person_account(uuid) TO identity_command_owner;
+GRANT EXECUTE ON FUNCTION identity.current_account_person() TO access_runtime;
+GRANT EXECUTE ON FUNCTION identity.create_person(uuid,uuid,text,text,bytea),identity.link_person(uuid,uuid,uuid,uuid,bigint,text,text,bytea),identity.person_command_outcome(text,uuid,uuid,uuid) TO identity_operator;
+''')
+    transfer_functions(connection,'identity','identity_operator_authority_owner',('person_link_creation_executor()',))
+    transfer_functions(connection,'identity','identity_account_verification_owner',('person_account_profile(uuid)','verify_person_account(uuid)'))
+    transfer_functions(connection,'identity','identity_account_projection_owner',('current_account_person()',))
+    transfer_functions(connection,'identity','identity_command_owner',('person_executor(text,uuid)','create_person(uuid,uuid,text,text,bytea)','link_person(uuid,uuid,uuid,uuid,bigint,text,text,bytea)','person_command_outcome(text,uuid,uuid,uuid)'))
+
+def downgrade():raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
--- /dev/null
+++ b/services/access/identity-migrations/versions/0023_language_preferences.py
@@ -0,0 +1,110 @@
+"""Account-owned desired language, revision and original write outcomes."""
+from alembic import op
+revision='identity_0023'
+down_revision='identity_0022'
+branch_labels=None
+depends_on=None
+
+SQL=r'''
+CREATE TABLE identity.account_language_preference(
+ account_id uuid PRIMARY KEY CHECK(account_id<>'00000000-0000-0000-0000-000000000000'),
+ preferred_locale text NOT NULL CHECK(preferred_locale IN ('en','pt')),
+ revision bigint NOT NULL CHECK(revision>0),
+ created_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ created_at timestamptz NOT NULL DEFAULT statement_timestamp(),
+ updated_by uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ updated_at timestamptz NOT NULL DEFAULT statement_timestamp());
+CREATE TABLE identity.language_preference_outcome(
+ account_id uuid NOT NULL CHECK(account_id<>'00000000-0000-0000-0000-000000000000'),
+ operation_id uuid NOT NULL CHECK(operation_id<>'00000000-0000-0000-0000-000000000000'),
+ fingerprint bytea NOT NULL CHECK(octet_length(fingerprint)=32),
+ preferred_locale text NOT NULL CHECK(preferred_locale IN ('en','pt')),
+ revision bigint NOT NULL CHECK(revision>0),
+ actor_id uuid NOT NULL REFERENCES identity.actor(id) ON DELETE RESTRICT,
+ created_at timestamptz NOT NULL DEFAULT statement_timestamp(),
+ PRIMARY KEY(account_id,operation_id));
+CREATE FUNCTION identity.language_outcome_immutable() RETURNS trigger
+ LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $f$
+BEGIN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='identity_preference_outcome_immutable';END $f$;
+CREATE TRIGGER language_outcome_retention BEFORE UPDATE OR DELETE OR TRUNCATE
+ ON identity.language_preference_outcome FOR EACH STATEMENT EXECUTE FUNCTION identity.language_outcome_immutable();
+ALTER TABLE identity.account_language_preference ENABLE ROW LEVEL SECURITY;
+ALTER TABLE identity.account_language_preference FORCE ROW LEVEL SECURITY;
+ALTER TABLE identity.language_preference_outcome ENABLE ROW LEVEL SECURITY;
+ALTER TABLE identity.language_preference_outcome FORCE ROW LEVEL SECURITY;
+CREATE POLICY migration_inspection ON identity.account_language_preference FOR SELECT TO identity_migrator USING(true);
+CREATE POLICY migration_inspection ON identity.language_preference_outcome FOR SELECT TO identity_migrator USING(true);
+CREATE POLICY own_language ON identity.account_language_preference TO identity_command_owner
+ USING(session_user='identity_preferences_runtime' AND current_setting('app.context_kind',true)='user' AND account_id::text=current_setting('app.account_id',true))
+ WITH CHECK(session_user='identity_preferences_runtime' AND current_setting('app.context_kind',true)='user' AND account_id::text=current_setting('app.account_id',true));
+CREATE POLICY own_language_outcomes ON identity.language_preference_outcome TO identity_command_owner
+ USING(session_user='identity_preferences_runtime' AND current_setting('app.context_kind',true)='user' AND account_id::text=current_setting('app.account_id',true))
+ WITH CHECK(session_user='identity_preferences_runtime' AND current_setting('app.context_kind',true)='user' AND account_id::text=current_setting('app.account_id',true));
+CREATE FUNCTION identity.read_account_language() RETURNS TABLE(preferred_locale text,revision bigint)
+ LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE observed record;
+BEGIN
+ IF session_user<>'identity_preferences_runtime' THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_preference_context_required';END IF;
+ SELECT * INTO observed FROM identity.current_account_actor();
+ IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_preference_context_required';END IF;
+ RETURN QUERY SELECT p.preferred_locale,p.revision FROM identity.account_language_preference p WHERE p.account_id=observed.account_id;
+ IF NOT FOUND THEN RETURN QUERY SELECT 'en'::text,0::bigint;END IF;
+END $f$;
+CREATE FUNCTION identity.set_account_language(p_operation uuid,p_expected bigint,p_locale text)
+ RETURNS TABLE(preferred_locale text,revision bigint)
+ LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE observed record;saved identity.language_preference_outcome;fingerprint bytea;current_revision bigint;next_revision bigint;
+BEGIN
+ IF session_user<>'identity_preferences_runtime' THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_preference_context_required';END IF;
+ IF p_operation IS NULL OR p_operation='00000000-0000-0000-0000-000000000000' OR p_expected IS NULL OR p_expected<0
+ OR p_locale IS NULL OR p_locale NOT IN ('en','pt') THEN RAISE EXCEPTION USING ERRCODE='IP004',MESSAGE='identity_preference_invalid';END IF;
+ SELECT * INTO observed FROM identity.current_account_actor();
+ IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_preference_context_required';END IF;
+ IF observed.actor_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='IP003',MESSAGE='identity_actor_setup_required';END IF;
+ fingerprint:=sha256(convert_to('account-language-v1:'||p_expected::text||':'||p_locale,'UTF8'));
+ PERFORM pg_advisory_xact_lock(hashtextextended('account-language-operation:'||observed.account_id::text||':'||p_operation::text,0));
+ SELECT o.* INTO saved FROM identity.language_preference_outcome o WHERE o.account_id=observed.account_id AND o.operation_id=p_operation;
+ IF FOUND THEN
+  IF saved.fingerprint IS DISTINCT FROM fingerprint THEN RAISE EXCEPTION USING ERRCODE='IP002',MESSAGE='identity_preference_operation_conflict';END IF;
+  RETURN QUERY SELECT saved.preferred_locale,saved.revision;RETURN;
+ END IF;
+ PERFORM pg_advisory_xact_lock(hashtextextended('account-language-account:'||observed.account_id::text,0));
+ SELECT p.revision INTO current_revision FROM identity.account_language_preference p WHERE p.account_id=observed.account_id FOR UPDATE;
+ current_revision:=coalesce(current_revision,0);
+ IF current_revision<>p_expected THEN RAISE EXCEPTION USING ERRCODE='IP001',MESSAGE='identity_preference_revision_conflict';END IF;
+ IF current_revision=9223372036854775807 THEN RAISE EXCEPTION USING ERRCODE='IP004',MESSAGE='identity_preference_revision_exhausted';END IF;
+ next_revision:=current_revision+1;
+ INSERT INTO identity.account_language_preference(account_id,preferred_locale,revision,created_by,updated_by)
+ VALUES(observed.account_id,p_locale,next_revision,observed.actor_id,observed.actor_id)
+ ON CONFLICT(account_id) DO UPDATE SET preferred_locale=excluded.preferred_locale,revision=excluded.revision,
+ updated_by=excluded.updated_by,updated_at=statement_timestamp();
+ INSERT INTO identity.language_preference_outcome(account_id,operation_id,fingerprint,preferred_locale,revision,actor_id)
+ VALUES(observed.account_id,p_operation,fingerprint,p_locale,next_revision,observed.actor_id);
+ RETURN QUERY SELECT p_locale,next_revision;
+END $f$;
+'''
+
+def upgrade():
+    from identity_baseline import verify_catalog
+    from studies_migration_support import strip_acl,transfer_functions
+    connection=op.get_bind()
+    verify_catalog(connection,'person_links')
+    row=connection.exec_driver_sql("SELECT rolsuper,rolinherit,rolcreaterole,rolcreatedb,rolcanlogin,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='identity_preferences_runtime'").one_or_none()
+    if row is None or tuple(row)!=(False,False,False,False,True,False,False):raise RuntimeError('identity_preferences_role_missing_or_unsafe')
+    if connection.exec_driver_sql("SELECT count(*) FROM pg_auth_members WHERE roleid='identity_preferences_runtime'::regrole OR member='identity_preferences_runtime'::regrole").scalar_one()!=0:raise RuntimeError('identity_preferences_role_membership_unsafe')
+    connection.exec_driver_sql(SQL,execution_options={'no_parameters':True})
+    strip_acl(connection,'identity',('language_outcome_immutable','read_account_language','set_account_language'))
+    for table in ('account_language_preference','language_preference_outcome'):
+        rows=connection.exec_driver_sql("SELECT DISTINCT CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(a.grantee)) END FROM pg_class c CROSS JOIN LATERAL aclexplode(c.relacl) a WHERE c.oid='identity."+table+"'::regclass AND a.grantee<>c.relowner").scalars().all()
+        for role in rows:connection.exec_driver_sql('REVOKE ALL ON identity.'+table+' FROM '+role)
+    connection.exec_driver_sql('''GRANT SELECT,INSERT,UPDATE ON identity.account_language_preference TO identity_command_owner;
+GRANT SELECT,INSERT ON identity.language_preference_outcome TO identity_command_owner;
+GRANT USAGE ON SCHEMA identity TO identity_preferences_runtime;
+SET LOCAL ROLE identity_account_projection_owner;
+GRANT EXECUTE ON FUNCTION identity.current_account_actor() TO identity_command_owner;
+RESET ROLE;
+GRANT EXECUTE ON FUNCTION identity.read_account_language(),identity.set_account_language(uuid,bigint,text) TO identity_preferences_runtime;
+''')
+    transfer_functions(connection,'identity','identity_command_owner',('read_account_language()','set_account_language(uuid,bigint,text)'))
+
+def downgrade():raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
--- a/services/access/identity_operator.py
+++ b/services/access/identity_operator.py
@@ -9,7 +9,7 @@
 import rfc8785
 from sqlalchemy import text
 
-from identity_operator_input import Command, EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand, parse_command, CommandValidationError
+from identity_operator_input import Command, CreatePersonCommand, LinkPersonCommand, EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand, parse_command, CommandValidationError
 
 
 class OperatorError(RuntimeError):
@@ -74,9 +74,39 @@
 
 
 @dataclass(frozen=True)
+class PersonTarget:
+    person_id: str
+
+
+@dataclass(frozen=True)
+class PersonLinkTarget:
+    account_id: str
+    person_id: str
+    actor_id: str
+
+
+@dataclass(frozen=True)
+class PersonResult:
+    command: Literal['person.create']
+    target: PersonTarget
+    disposition: Literal['created', 'unchanged']
+    revision: str
+    event_id: str | None
+
+
+@dataclass(frozen=True)
+class PersonLinkResult:
+    command: Literal['account.link_person']
+    target: PersonLinkTarget
+    disposition: Literal['created', 'unchanged']
+    revision: str
+    event_id: str | None
+
+
+@dataclass(frozen=True)
 class Receipt:
     operation_id: str
-    result: EnsureAccountActorResult | RegisterResult | RetireMembershipResult | JoinMembershipResult
+    result: PersonResult | PersonLinkResult | EnsureAccountActorResult | RegisterResult | RetireMembershipResult | JoinMembershipResult
     command_version: int
     result_version: int
     committed_at: datetime
@@ -90,9 +120,11 @@
     """
     value = asdict(command)
     value['operation_id'] = str(UUID(value['operation_id']))
-    for name in ('actor_id', 'account_id'):
+    for name in ('actor_id', 'account_id', 'person_id'):
         if name in value['payload']:
             value['payload'][name] = str(UUID(value['payload'][name]))
+    if isinstance(command, LinkPersonCommand):
+        value['payload'].pop('expected_revision' if command.payload.expected_absent else 'expected_absent')
     if value['scope']['kind'] == 'organization':
         value['scope']['org_id'] = str(UUID(value['scope']['org_id']))
     return rfc8785.dumps(value)
@@ -132,6 +164,8 @@
 
 
 def _receipt(row, operation_id, command='actor.register_system'):
+    if command in ('person.create', 'account.link_person'):
+        return _person_receipt(row, operation_id, command)
     if command in ('membership.retire', 'membership.join'):
         return _membership_receipt(row, operation_id, command)
     if row is None:
@@ -162,6 +196,30 @@
             result['disposition'], None, event), 1, 1, committed_at)
     return Receipt(operation_id, RegisterResult('actor.register_system', ActorTarget(target),
                    result['disposition'], None, event), 1, 1, committed_at)
+
+
+def _person_receipt(row, operation_id, command):
+    if row is None:
+        return None
+    valid = False
+    try:
+        result, cv, rv, instant = row
+        fields = {'person_id'} if command == 'person.create' else {'account_id','person_id','actor_id'}
+        valid = (type(cv) is int and cv == 1 and type(rv) is int and rv == 1
+            and type(result) is dict and set(result) == {'target','disposition','revision','event_id'}
+            and type(result['target']) is dict and set(result['target']) == fields
+            and result['disposition'] in ('created','unchanged') and result['revision'] == '1'
+            and isinstance(instant, datetime) and instant.tzinfo is not None
+            and ((result['disposition'] == 'created') == (result['event_id'] is not None)))
+        if valid:
+            for value in list(result['target'].values()) + ([result['event_id']] if result['event_id'] else []):
+                valid = valid and type(value) is str and UUID(value).int != 0 and str(UUID(value)) == value
+    except (ValueError, TypeError, AttributeError, KeyError):
+        valid = False
+    if not valid:
+        raise OperatorError('operation_verification_unavailable',operation_id)
+    model, target = (PersonResult,PersonTarget) if command == 'person.create' else (PersonLinkResult,PersonLinkTarget)
+    return Receipt(operation_id,model(command,target(**result['target']),result['disposition'],result['revision'],result['event_id']),1,1,instant)
 
 
 def _membership_receipt(row, operation_id, command='membership.retire'):
@@ -223,7 +281,7 @@
     except Exception as error:
         original = getattr(error, 'orig', None)
         state = getattr(original, 'sqlstate', None)
-        failure = {'IC001': 'operation_busy', 'IC002': 'access_denied',
+        failure = {'IC001': 'operation_busy', 'IC002': 'access_denied', '42501': 'access_denied',
             'IC003': 'operation_conflict', 'IC004': 'operation_verification_unavailable',
             'IC005': 'command_invalid'}.get(state, 'operation_unavailable')
     if failure is not None:
@@ -236,6 +294,16 @@
     deadline = time.monotonic() + 10
     command = parse_command(body)
     operation_id = str(UUID(command.operation_id))
+    if isinstance(command, (CreatePersonCommand, LinkPersonCommand)):
+        parameters = dict(operation=operation_id,person=str(UUID(command.payload.person_id)),reason=command.reason_code,
+            evidence=command.evidence_ref,canonical=canonical_command(command))
+        if isinstance(command, LinkPersonCommand):
+            parameters.update(account=str(UUID(command.payload.account_id)),actor=str(UUID(command.payload.actor_id)),
+                revision=command.payload.expected_revision)
+            statement = 'SELECT * FROM identity.link_person(CAST(:operation AS uuid),CAST(:account AS uuid),CAST(:person AS uuid),CAST(:actor AS uuid),CAST(:revision AS bigint),:reason,:evidence,:canonical)'
+        else:
+            statement = 'SELECT * FROM identity.create_person(CAST(:operation AS uuid),CAST(:person AS uuid),:reason,:evidence,:canonical)'
+        return _run(connection,operation_id,statement,parameters,deadline,command.command)
     if isinstance(command, EnsureAccountActorCommand):
         return _run(connection, operation_id,
             'SELECT * FROM identity.ensure_account_actor(CAST(:operation AS uuid),CAST(:account AS uuid),'
@@ -272,7 +340,7 @@
              evidence=command.evidence_ref, canonical=canonical), deadline)
 
 
-def outcome(connection, operation_id, *, command='actor.register_system', org_id=None, account_id=None):
+def outcome(connection, operation_id, *, command='actor.register_system', org_id=None, account_id=None, person_id=None):
     deadline = time.monotonic() + 10
     invalid = False
     try:
@@ -281,7 +349,20 @@
             operation_id = str(UUID(operation_id))
     except (ValueError, TypeError, AttributeError):
         invalid = True
-    if command in ('membership.retire', 'membership.join'):
+    if command in ('person.create','account.link_person'):
+        try:
+            invalid = invalid or org_id is not None or type(person_id) is not str or not UUID(person_id).int or str(UUID(person_id)) != person_id.lower()
+            person_id = str(UUID(person_id))
+            if command == 'account.link_person':
+                invalid = invalid or type(account_id) is not str or not UUID(account_id).int or str(UUID(account_id)) != account_id.lower()
+                account_id = str(UUID(account_id))
+            else:
+                invalid = invalid or account_id is not None
+        except (ValueError, TypeError, AttributeError):
+            invalid = True
+    elif person_id is not None:
+        invalid = True
+    elif command in ('membership.retire', 'membership.join'):
         try:
             for value in (org_id, account_id):
                 if type(value) is not str or str(UUID(value)) != value.lower() or not UUID(value).int:
@@ -299,6 +380,10 @@
         invalid = True
     if invalid:
         raise OperatorError('command_invalid')
+    if command in ('person.create','account.link_person'):
+        return _run(connection,operation_id,
+            'SELECT * FROM identity.person_command_outcome(:command,CAST(:operation AS uuid),CAST(:person AS uuid),CAST(:account AS uuid))',
+            dict(command=command,operation=operation_id,person=person_id,account=account_id),deadline,command)
     if command in ('membership.retire', 'membership.join'):
         return _run(connection, operation_id,
             ('SELECT * FROM identity.' + ('membership_join_outcome' if command == 'membership.join' else 'membership_retirement_outcome') + '(CAST(:operation AS uuid),CAST(:org AS uuid),CAST(:account AS uuid))'),
--- a/services/access/identity_operator_input.py
+++ b/services/access/identity_operator_input.py
@@ -97,7 +97,36 @@
     command: Literal['membership.retire'] = field(default='membership.retire', init=False)
 
 
-Command = RegisterSystemCommand | EnsureAccountActorCommand | JoinMembershipCommand | RetireMembershipCommand
+@dataclass(frozen=True, repr=False)
+class CreatePersonPayload:
+    person_id: str
+    expected_absent: Literal[True]
+
+
+@dataclass(frozen=True, repr=False)
+class LinkPersonPayload:
+    account_id: str
+    person_id: str
+    actor_id: str
+    expected_absent: Literal[True] | None = None
+    expected_revision: str | None = None
+
+
+@dataclass(frozen=True, repr=False)
+class CreatePersonCommand(_Envelope):
+    scope: PlatformScope
+    payload: CreatePersonPayload
+    command: Literal['person.create'] = field(default='person.create', init=False)
+
+
+@dataclass(frozen=True, repr=False)
+class LinkPersonCommand(_Envelope):
+    scope: PlatformScope
+    payload: LinkPersonPayload
+    command: Literal['account.link_person'] = field(default='account.link_person', init=False)
+
+
+Command = CreatePersonCommand | LinkPersonCommand | RegisterSystemCommand | EnsureAccountActorCommand | JoinMembershipCommand | RetireMembershipCommand
 _UUID = re.compile(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
 _DECIMAL = re.compile(r'[1-9][0-9]{0,18}')
 _ACTOR_KEY = re.compile(r'[a-z][a-z0-9_.:-]{0,127}')
@@ -199,6 +228,23 @@
     common = dict(schema_version=1, operation_id=operation_id, reason_code=reason, evidence_ref=evidence)
     name = doc['command']
     _require(type(name) is str)
+    if name in ('person.create', 'account.link_person'):
+        scope = _object(doc['scope'], {'kind'})
+        _require(scope['kind'] == 'platform')
+        scope = PlatformScope()
+        if name == 'person.create':
+            payload = _object(doc['payload'], {'person_id','expected_absent'})
+            _require(payload['expected_absent'] is True)
+            return CreatePersonCommand(**common, scope=scope, payload=CreatePersonPayload(_uuid(payload['person_id']),True))
+        payload = _object(doc['payload'], {'account_id','person_id','actor_id'}, {'expected_absent','expected_revision'})
+        _require(evidence is not None and (('expected_absent' in payload) != ('expected_revision' in payload)))
+        absent = payload.get('expected_absent')
+        revision = payload.get('expected_revision')
+        if 'expected_absent' in payload:
+            _require(absent is True)
+        else:
+            revision = _decimal(revision)
+        return LinkPersonCommand(**common, scope=scope, payload=LinkPersonPayload(_uuid(payload['account_id']),_uuid(payload['person_id']),_uuid(payload['actor_id']),absent,revision))
     if name in ('actor.register_system', 'account_actor.ensure'):
         scope = _object(doc['scope'], {'kind'})
         _require(scope['kind'] == 'platform')
--- /dev/null
+++ b/services/access/identity_preferences.py
@@ -0,0 +1,144 @@
+"""Restricted own-account language preferences; authentication precedes all locks."""
+import asyncio
+import hmac
+import inspect
+import json
+import re
+import time
+from uuid import UUID
+from typing import Literal
+import psycopg
+from fastapi import APIRouter,HTTPException,Request,Security
+from fastapi.security import HTTPBearer,APIKeyHeader
+from fastapi.responses import JSONResponse
+from pydantic import BaseModel,Field
+from sqlalchemy import text
+from sqlalchemy.exc import SQLAlchemyError
+from studies_identity import AsyncDatabase
+
+LIMIT=2048
+REVISION=re.compile(r'0|[1-9][0-9]{0,18}')
+HEADERS={'Cache-Control':'private, no-store','Vary':'Authorization, X-Service-Key'}
+BEARER=HTTPBearer(auto_error=False,scheme_name='IdentityPreferenceBearer')
+SERVICE=APIKeyHeader(name='X-Service-Key',auto_error=False,scheme_name='IdentityPreferenceServiceKey')
+SECURITY=[{'IdentityPreferenceBearer':[],'IdentityPreferenceServiceKey':[]}]
+
+class LanguagePreference(BaseModel):
+    preferred_locale:Literal['en','pt']
+    revision:str=Field(pattern=r'^(0|[1-9][0-9]{0,18})$')
+
+class PreferenceError(Exception):
+    def __init__(self,status,code):self.status,self.code=status,code
+
+def remaining(deadline):
+    value=deadline-time.monotonic()
+    if value<=0:raise PreferenceError(503,'identity.preference_unavailable')
+    return value
+
+def response(row):
+    if (not isinstance(row,dict) or set(row)!={'preferred_locale','revision'}
+            or row['preferred_locale'] not in ('en','pt')
+            or type(row['revision']) is not int or not 0<=row['revision']<=9223372036854775807):
+        raise PreferenceError(503,'identity.preference_unavailable')
+    return {'preferred_locale':row['preferred_locale'],'revision':str(row['revision'])}
+
+def parse(raw):
+    def pairs(values):
+        result={}
+        for key,value in values:
+            if key in result:raise ValueError()
+            result[key]=value
+        return result
+    try:
+        body=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs)
+        if type(body) is not dict or set(body)!={'operation_id','expected_revision','preferred_locale'}:raise ValueError()
+        if type(body['preferred_locale']) is not str or body['preferred_locale'] not in ('en','pt'):raise ValueError()
+        revision=body['expected_revision']
+        if type(revision) is not str or REVISION.fullmatch(revision) is None or int(revision)>9223372036854775807:raise ValueError()
+        operation=body['operation_id']
+        if type(operation) is not str or not UUID(operation).int or str(UUID(operation))!=operation.lower():raise ValueError()
+        return {'operation':str(UUID(operation)),'expected':int(revision),'locale':body['preferred_locale']}
+    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError):
+        raise PreferenceError(422,'identity.preference_invalid') from None
+
+class PreferenceStore:
+    def __init__(self,db):self.db=db
+    async def execute(self,account,deadline,command=None):
+        if self.db is None:raise PreferenceError(503,'identity.preference_unavailable')
+        try:
+            async with asyncio.timeout(remaining(deadline)):
+                async with self.db.begin(deadline) as connection:
+                    if command is None:await connection.execute(text('SET TRANSACTION READ ONLY'))
+                    milliseconds=max(1,int(remaining(deadline)*1000))
+                    await connection.execute(text("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',:account,true),set_config('app.org_id','',true),set_config('app.actor_id','',true),set_config('statement_timeout',:statement,true),set_config('lock_timeout',:lock,true),set_config('idle_in_transaction_session_timeout',:idle,true)"),
+                        {'account':str(account),'statement':str(min(2000,milliseconds)),'lock':str(min(1000,milliseconds)),'idle':str(milliseconds)})
+                    statement='SELECT preferred_locale,revision FROM identity.read_account_language()' if command is None else 'SELECT preferred_locale,revision FROM identity.set_account_language(CAST(:operation AS uuid),CAST(:expected AS bigint),:locale)'
+                    row=(await connection.execute(text(statement),command)).mappings().one_or_none()
+                    value=response(row)
+                    remaining(deadline)
+                remaining(deadline)
+                return value
+        except PreferenceError:raise
+        except (SQLAlchemyError,psycopg.Error,OSError,TimeoutError,ValueError,TypeError):
+            # SQLSTATE only: never stringify driver errors containing SQL/parameters.
+            import sys
+            error=sys.exception();state=getattr(getattr(error,'orig',error),'sqlstate',None)
+            states={'IP001':(409,'identity.preference_revision_conflict'),
+                    'IP002':(409,'identity.preference_operation_conflict'),
+                    'IP003':(409,'identity.actor_setup_required'),
+                    'IP004':(422,'identity.preference_invalid'),
+                    '42501':(403,'access_denied')}
+            raise PreferenceError(*states.get(state,(503,'identity.preference_unavailable'))) from None
+
+def configured_database(environment):
+    url=environment.get('IDENTITY_PREFERENCES_DATABASE_URL')
+    if not url:return None
+    from sqlalchemy.engine import make_url
+    try:
+        parsed=make_url(url)
+        if parsed.username!='identity_preferences_runtime' or parsed.drivername not in ('postgresql','postgresql+psycopg') or parsed.query:raise ValueError()
+    except (SQLAlchemyError,TypeError,ValueError):
+        raise RuntimeError('identity_preferences_configuration_invalid') from None
+    return AsyncDatabase(url)
+
+def router(db,authenticate,environment):
+    routes=APIRouter();store=PreferenceStore(db)
+    async def handle(request,write=False):
+        deadline=time.monotonic()+3
+        try:
+            async with asyncio.timeout(remaining(deadline)):
+                key=environment.get('IDENTITY_PREFERENCES_SERVICE_KEY','')
+                supplied=request.headers.get('x-service-key','')
+                if not key:raise PreferenceError(503,'identity.preference_unavailable')
+                if not supplied or not hmac.compare_digest(key.encode(),supplied.encode()):raise PreferenceError(403,'access_denied')
+                authorization=request.headers.get('authorization','')
+                if not authorization.startswith('Bearer ') or not authorization[7:].strip():raise PreferenceError(401,'authentication_required')
+                account=await authenticate(authorization) if inspect.iscoroutinefunction(authenticate) else await asyncio.to_thread(authenticate,authorization)
+                if not isinstance(account,(UUID,str)) or not UUID(str(account)).int:raise PreferenceError(503,'identity.preference_unavailable')
+                account=UUID(str(account))
+                if request.query_params:raise PreferenceError(422,'identity.preference_invalid')
+                command=None
+                if write:
+                    raw=bytearray()
+                    async for chunk in request.stream():
+                        if len(raw)+len(chunk)>LIMIT:raise PreferenceError(422,'identity.preference_invalid')
+                        raw.extend(chunk)
+                    command=parse(bytes(raw))
+                value=await store.execute(account,deadline,command)
+                return JSONResponse(value,headers=HEADERS)
+        except PreferenceError as error:
+            return JSONResponse({'detail':{'code':error.code}},status_code=error.status,headers=HEADERS)
+        except HTTPException as error:
+            status=error.status_code if error.status_code in (401,403) else 503
+            code={401:'authentication_required',403:'access_denied'}.get(status,'identity.preference_unavailable')
+            return JSONResponse({'detail':{'code':code}},status_code=status,headers=HEADERS)
+        except (TimeoutError,ValueError,TypeError,OSError):
+            return JSONResponse({'detail':{'code':'identity.preference_unavailable'}},status_code=503,headers=HEADERS)
+
+    schema={'type':'object','additionalProperties':False,'required':['operation_id','expected_revision','preferred_locale'],'properties':{
+        'operation_id':{'type':'string','format':'uuid'},'expected_revision':{'type':'string','pattern':'^(0|[1-9][0-9]{0,18})$'},'preferred_locale':{'type':'string','enum':['en','pt']}}}
+    @routes.get('/v2/me/preferences/language',response_model=LanguagePreference,openapi_extra={'security':SECURITY})
+    async def read(request:Request,bearer=Security(BEARER),service=Security(SERVICE)):return await handle(request)
+    @routes.put('/v2/me/preferences/language',response_model=LanguagePreference,openapi_extra={'security':SECURITY,'requestBody':{'required':True,'content':{'application/json':{'schema':schema}}}})
+    async def write(request:Request,bearer=Security(BEARER),service=Security(SERVICE)):return await handle(request,True)
+    return routes
--- a/services/access/main.py
+++ b/services/access/main.py
@@ -20,7 +20,7 @@
     actor_id: UUID
 
 
-def create_app(db=None, authenticate=None, *, studies_provider=None, studies_identity_db=None, studies_setup_db=None, studies_db=None):
+def create_app(db=None, authenticate=None, *, studies_provider=None, studies_identity_db=None, studies_setup_db=None, studies_db=None, preferences_db=None):
     app=FastAPI(title='Shared current access',version='1.0.0')
     db=db or create_engine(os.environ.get('ACCESS_DATABASE_URL','postgresql+psycopg://access_runtime@localhost/pts'),pool_pre_ping=True,pool_timeout=5,hide_parameters=True,connect_args={'connect_timeout':5})
 
@@ -71,6 +71,9 @@
 
     app.include_router(studies.router())
 
+    from identity_preferences import router as preferences_router,configured_database
+    app.include_router(preferences_router(preferences_db if preferences_db is not None else configured_database(os.environ),authenticate or auth,os.environ))
+
     # FastAPI gathers separate security dependencies as alternatives; this operation
     # requires their conjunction. Keep its ordinary security scheme definitions.
     original_openapi = app.openapi
@@ -78,6 +81,9 @@
         schema = original_openapi()
         for path in ('/v2/check','/v2/enrollments/scribeswell-studies'):
             schema['paths'][path]['post']['security'] = [{'KdgBearer': [], 'KdgServiceKey': []}]
+        from identity_preferences import SECURITY as preference_security
+        for method in ('get','put'):
+            schema['paths']['/v2/me/preferences/language'][method]['security']=preference_security
         return schema
     app.openapi = openapi
 
--- a/services/access/openapi.json
+++ b/services/access/openapi.json
@@ -200,6 +200,29 @@
           }
         },
         "title": "HTTPValidationError",
+        "type": "object"
+      },
+      "LanguagePreference": {
+        "properties": {
+          "preferred_locale": {
+            "enum": [
+              "en",
+              "pt"
+            ],
+            "title": "Preferred Locale",
+            "type": "string"
+          },
+          "revision": {
+            "pattern": "^(0|[1-9][0-9]{0,18})$",
+            "title": "Revision",
+            "type": "string"
+          }
+        },
+        "required": [
+          "preferred_locale",
+          "revision"
+        ],
+        "title": "LanguagePreference",
         "type": "object"
       },
       "OrganizationDecision": {
@@ -389,6 +412,15 @@
       }
     },
     "securitySchemes": {
+      "IdentityPreferenceBearer": {
+        "scheme": "bearer",
+        "type": "http"
+      },
+      "IdentityPreferenceServiceKey": {
+        "in": "header",
+        "name": "X-Service-Key",
+        "type": "apiKey"
+      },
       "KdgBearer": {
         "scheme": "bearer",
         "type": "http"
@@ -813,6 +845,85 @@
         ],
         "summary": "Enroll"
       }
+    },
+    "/v2/me/preferences/language": {
+      "get": {
+        "operationId": "read_v2_me_preferences_language_get",
+        "responses": {
+          "200": {
+            "content": {
+              "application/json": {
+                "schema": {
+                  "$ref": "#/components/schemas/LanguagePreference"
+                }
+              }
+            },
+            "description": "Successful Response"
+          }
+        },
+        "security": [
+          {
+            "IdentityPreferenceBearer": [],
+            "IdentityPreferenceServiceKey": []
+          }
+        ],
+        "summary": "Read"
+      },
+      "put": {
+        "operationId": "write_v2_me_preferences_language_put",
+        "requestBody": {
+          "content": {
+            "application/json": {
+              "schema": {
+                "additionalProperties": false,
+                "properties": {
+                  "expected_revision": {
+                    "pattern": "^(0|[1-9][0-9]{0,18})$",
+                    "type": "string"
+                  },
+                  "operation_id": {
+                    "format": "uuid",
+                    "type": "string"
+                  },
+                  "preferred_locale": {
+                    "enum": [
+                      "en",
+                      "pt"
+                    ],
+                    "type": "string"
+                  }
+                },
+                "required": [
+                  "operation_id",
+                  "expected_revision",
+                  "preferred_locale"
+                ],
+                "type": "object"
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
+                  "$ref": "#/components/schemas/LanguagePreference"
+                }
+              }
+            },
+            "description": "Successful Response"
+          }
+        },
+        "security": [
+          {
+            "IdentityPreferenceBearer": [],
+            "IdentityPreferenceServiceKey": []
+          }
+        ],
+        "summary": "Write"
+      }
     }
   }
 }
--- a/services/access/operator_cli.py
+++ b/services/access/operator_cli.py
@@ -14,7 +14,7 @@
 import identity_operator as adapter
 import access_operator
 import access_operator_input
-from identity_operator_input import parse_command, EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand, CommandValidationError
+from identity_operator_input import parse_command, CreatePersonCommand, LinkPersonCommand, EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand, CommandValidationError
 from identity_operator_target import load_target, TargetError, ROOT
 import dev
 import images
@@ -95,9 +95,13 @@
     if action == 'execute':
         body = value.encode('utf-8')
         command = parse_command(body)
-        if not isinstance(command, (EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand)) or _uuid(command.operation_id) != operation_id:
+        if not isinstance(command, (CreatePersonCommand, LinkPersonCommand, EnsureAccountActorCommand, RegisterSystemCommand, RetireMembershipCommand, JoinMembershipCommand)) or _uuid(command.operation_id) != operation_id:
             raise ValueError()
         command_name = command.command
+    elif action == 'outcome' and type(value) is dict and value.get('command') in ('person.create','account.link_person') and set(value) == ({'command','person_id'} if value['command']=='person.create' else {'command','person_id','account_id'}):
+        context = {'command':value['command'],'person_id':_uuid(value['person_id'])}
+        if value['command']=='account.link_person':context['account_id']=_uuid(value['account_id'])
+        command_name=value['command']
     elif action == 'outcome' and type(value) is dict and set(value) == {'command','org_id','account_id'} and value['command'] in ('membership.retire','membership.join'):
         context = {'command':value['command'],'org_id':_uuid(value['org_id']),'account_id':_uuid(value['account_id'])}
         command_name = value['command']
@@ -160,27 +164,34 @@
         parser.add_argument('--operation-id')
         parser.add_argument('--org-id')
         parser.add_argument('--account-id')
+        parser.add_argument('--person-id')
         actual_argv = sys.argv[1:] if argv is None else argv
         flags = [item for item in actual_argv if item.startswith('--')]
         if len(flags) != len(set(flags)) or any('=' in item for item in flags):
             raise ValueError()
         args = parser.parse_args(actual_argv)
         if args.action == 'execute':
-            if args.command_file is None or args.command is not None or args.operation_id is not None or args.org_id is not None or args.account_id is not None:
+            if args.command_file is None or args.command is not None or args.operation_id is not None or args.org_id is not None or args.account_id is not None or args.person_id is not None:
                 raise ValueError()
             body = dev.read(Path(__import__('os').path.abspath(args.command_file)))
             command = parse_command(body)
             operation_id = _uuid(command.operation_id)
-            if not isinstance(command,(EnsureAccountActorCommand,RegisterSystemCommand,RetireMembershipCommand,JoinMembershipCommand)):
+            if not isinstance(command,(CreatePersonCommand,LinkPersonCommand,EnsureAccountActorCommand,RegisterSystemCommand,RetireMembershipCommand,JoinMembershipCommand)):
                 raise adapter.OperatorError('command_unsupported',operation_id)
             command_name = command.command
             value = body.decode('utf-8')
         else:
-            if args.command_file is not None or args.command not in ('actor.register_system','account_actor.ensure','membership.retire','membership.join'):
+            if args.command_file is not None or args.command not in ('actor.register_system','account_actor.ensure','membership.retire','membership.join','person.create','account.link_person'):
                 raise ValueError()
             operation_id = _uuid(args.operation_id)
             command_name = args.command
-            if args.command in ('membership.retire','membership.join'):
+            if args.command in ('person.create','account.link_person'):
+                if args.org_id is not None or (args.command=='person.create' and args.account_id is not None):raise ValueError()
+                value=dict(command=args.command,person_id=_uuid(args.person_id))
+                if args.command=='account.link_person':value['account_id']=_uuid(args.account_id)
+            elif args.person_id is not None:
+                raise ValueError()
+            elif args.command in ('membership.retire','membership.join'):
                 value = dict(command=args.command,org_id=_uuid(args.org_id),account_id=_uuid(args.account_id))
             elif args.command == 'account_actor.ensure':
                 if args.org_id is not None:
@@ -198,6 +209,9 @@
         if command_name == 'account_actor.ensure':
             expected_target = ({k:str(UUID(getattr(command.payload,k))) for k in ('account_id','actor_id')}
                 if args.action == 'execute' else {'account_id':value['account_id']})
+        if command_name in ('person.create','account.link_person'):
+            expected_target=({k:str(UUID(getattr(command.payload,k))) for k in (('person_id',) if command_name=='person.create' else ('account_id','person_id','actor_id'))}
+                if args.action=='execute' else {k:v for k,v in value.items() if k!='command'})
         target = load_target(args.target)
         request = [args.action,str(target.path),value,operation_id]
         try:
--- /dev/null
+++ b/services/access/tests/language_types.test.ts
@@ -0,0 +1,8 @@
+// Compile-only consumer proof against installer-generated owner wire types.
+import type {LanguagePreference, WriteV2MePreferencesLanguagePutData} from '../contracts/generated/types.gen';
+type Equal<A, B> = (<T>() => T extends A ? 1 : 2) extends (<T>() => T extends B ? 1 : 2) ? true : false;
+type Assert<T extends true> = T;
+export type ClosedLocale = Assert<Equal<LanguagePreference['preferred_locale'], 'en' | 'pt'>>;
+export type DecimalRevision = Assert<Equal<LanguagePreference['revision'], string>>;
+export type PreferenceFields = Assert<Equal<keyof LanguagePreference, 'preferred_locale' | 'revision'>>;
+export type ClosedInput = Assert<Equal<keyof NonNullable<WriteV2MePreferencesLanguagePutData['body']>, 'operation_id' | 'expected_revision' | 'preferred_locale'>>;
--- /dev/null
+++ b/services/access/tests/qualify_identity_transition.py
@@ -0,0 +1,201 @@
+"""Leave-only retained identity/member compatibility proof; root prepares all fixtures.
+
+No infrastructure/Auth/bootstrap/reference changes. Business transitions use protected
+commands; the sole owner mutation disables/restores one explicitly named authority.
+"""
+import argparse
+from concurrent.futures import ThreadPoolExecutor
+from copy import deepcopy
+import json
+import os
+from pathlib import Path
+import stat
+import sys
+from uuid import UUID,uuid4
+from sqlalchemy import text
+from sqlalchemy.engine import make_url
+
+sys.path.insert(0,str(Path(__file__).resolve().parent))
+from qualify_person_links import Qualification,Journal,safe_diagnostic,APPROVED_RUN,APPROVED_PORT
+
+
+def uuid(value):
+    if type(value) is not str or not UUID(value).int or str(UUID(value))!=value:raise ValueError('transition_fixture_uuid_invalid')
+    return value
+
+
+def decimal(value):
+    if type(value) is not str or not value.isascii() or not value.isdecimal() or value.startswith('0') or len(value)>19 or int(value)>9223372036854775807:
+        raise ValueError('transition_fixture_revision_invalid')
+    return value
+
+
+def load_fixture(path,run_id,port):
+    if run_id!=APPROVED_RUN or type(port) is not int or port!=APPROVED_PORT:raise ValueError('transition_target_not_approved')
+    path=Path(path).absolute()
+    if path.is_symlink() or path.parent.is_symlink():raise ValueError('transition_fixture_invalid')
+    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
+    try:
+        info=os.fstat(fd)
+        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o600 or info.st_uid!=os.getuid() or info.st_size>65536:raise ValueError('transition_fixture_invalid')
+        with os.fdopen(os.dup(fd),'rb') as stream:value=json.load(stream)
+    finally:os.close(fd)
+    required={'run_id','port','database','owner_url','operator_url','runtime_url','legacy_probe_url','org_ids','retained_accounts','replacement','receipt_authority_id'}
+    if type(value) is not dict or set(value)!=required or value['run_id']!=run_id or value['port']!=port:raise ValueError('transition_fixture_invalid')
+    for key,login in [('owner_url','identity_migrator'),('operator_url','identity_operator'),('runtime_url','access_runtime'),('legacy_probe_url','identity_legacy_probe_runtime')]:
+        parsed=make_url(value[key])
+        if (parsed.drivername,parsed.username,parsed.host,parsed.port,parsed.database,bool(parsed.query))!=('postgresql',login,'127.0.0.1',port,value['database'],False):raise ValueError('transition_fixture_target_invalid')
+    if type(value['org_ids']) is not list or len(value['org_ids'])!=2 or len(set(map(uuid,value['org_ids'])))!=2:raise ValueError('transition_fixture_org_invalid')
+    accounts=value['retained_accounts']
+    if type(accounts) is not list or len(accounts)!=3:raise ValueError('transition_fixture_cohort_invalid')
+    for account in accounts:
+        if type(account) is not dict or set(account)!={'account_id','actor_id','person_id','membership_id'}:raise ValueError('transition_fixture_cohort_invalid')
+        for name in ('account_id','actor_id','person_id'):uuid(account[name])
+        decimal(account['membership_id'])
+        if account['actor_id']!=account['account_id']:raise ValueError('transition_legacy_actor_not_preserved')
+    if any(len({a[key] for a in accounts})!=3 for key in ('account_id','person_id','membership_id')):raise ValueError('transition_fixture_cohort_invalid')
+    replacement=value['replacement']
+    if type(replacement) is not dict or set(replacement)!={'account_id','actor_id','person_id'}:raise ValueError('transition_fixture_cohort_invalid')
+    for item in replacement.values():uuid(item)
+    if replacement['person_id']!=accounts[2]['person_id'] or replacement['account_id'] in {a['account_id'] for a in accounts} or replacement['actor_id'] in {a['actor_id'] for a in accounts}:raise ValueError('transition_replacement_binding_invalid')
+    uuid(value['receipt_authority_id'])
+    return value
+
+
+class Transition(Qualification):
+    def invoke(self,value,lookup=False,key='operator_url'):
+        if value['command'] in ('person.create','account.link_person'):
+            return super().invoke(value,lookup,key)
+        reference=dict(stage='outcome' if lookup else 'execute',command=value['command'],operation_id=value['operation_id'],
+            target=dict(org_id=value['scope']['org_id'],account_id=value['payload']['account_id']),credential_kind=key)
+        self.record(status='attempting',**reference);db=self.engine(key)
+        try:
+            with db.connect() as connection:
+                login=make_url(self.fixture[key]).username
+                assert tuple(connection.execute(text('SELECT session_user,current_user')).one())==(login,login)
+                connection.rollback()
+                receipt=(__import__('identity_operator').outcome(connection,value['operation_id'],command=value['command'],
+                    org_id=value['scope']['org_id'],account_id=value['payload']['account_id']) if lookup else
+                    __import__('identity_operator').execute(connection,json.dumps(value,separators=(',',':')).encode()))
+                self.record(status='committed' if receipt is not None else 'unresolved',**reference)
+                return receipt
+        except Exception as error:
+            self.record(status='failed',diagnostic=safe_diagnostic(error),**reference);raise
+        finally:db.dispose()
+    def membership(self,command,account,org,**payload):
+        return dict(schema_version=1,operation_id=str(uuid4()),command=command,scope=dict(kind='organization',org_id=org),
+            payload=dict(account_id=account,**payload),reason_code='synthetic_fixture',evidence_ref='synthetic:identity-transition')
+    def legacy(self,account,org,member):
+        db=self.engine('legacy_probe_url')
+        try:
+            with db.begin() as connection:
+                connection.execute(text('SET LOCAL ROLE authenticated'))
+                claims=dict(sub=account,role='authenticated',org_id=org,member_id=member)
+                connection.execute(text("SELECT set_config('request.jwt.claims',:claims,true)"),dict(claims=json.dumps(claims)))
+                return [row[0] for row in connection.execute(text('SELECT role FROM public.get_user_roles()')).all()]
+        finally:db.dispose()
+    def hook(self,account,org):
+        db=self.engine('legacy_probe_url')
+        try:
+            with db.begin() as connection:
+                connection.execute(text('SET LOCAL ROLE supabase_auth_admin'))
+                event=dict(user_id=account,user_metadata=dict(current_org_id=org),claims=dict(sub=account,role='authenticated'))
+                return connection.execute(text('SELECT identity.custom_access_token_hook(CAST(:event AS jsonb))'),dict(event=json.dumps(event))).scalar_one()['claims']
+        finally:db.dispose()
+    def validate_probe(self):
+        rows=self.sql("SELECT r.rolsuper,r.rolinherit,r.rolcreaterole,r.rolcreatedb,r.rolcanlogin,r.rolreplication,r.rolbypassrls FROM pg_roles r WHERE r.rolname='identity_legacy_probe_runtime'",key='legacy_probe_url')
+        assert [tuple(row) for row in rows]==[(False,False,False,False,True,False,False)]
+        rows=self.sql("SELECT pg_get_userbyid(roleid),admin_option,to_jsonb(m)->>'inherit_option',to_jsonb(m)->>'set_option' FROM pg_auth_members m WHERE member=(SELECT oid FROM pg_roles WHERE rolname='identity_legacy_probe_runtime') ORDER BY 1",key='legacy_probe_url')
+        assert [tuple(row) for row in rows]==[('authenticated',False,'false','true'),('supabase_auth_admin',False,'false','true')]
+    def revoke_receipt(self,link):
+        authority=self.fixture['receipt_authority_id'];account=link['payload']['account_id']
+        rows=self.sql("SELECT database_login::text,command,scope_kind,org_id,target_account_id::text,enabled FROM identity.operator_authorities WHERE id=CAST(:id AS uuid)",dict(id=authority))
+        assert [tuple(row) for row in rows]==[('identity_operator','account.link_person','platform',None,account,True)]
+        self.record(stage='authority-revoke',status='attempting',authority_id=authority,operation_id=link['operation_id'])
+        try:
+            self.sql('UPDATE identity.operator_authorities SET enabled=false WHERE id=CAST(:id AS uuid)',dict(id=authority))
+            self.denied(link,lookup=True,code='access_denied')
+            self.record(stage='authority-revoke',status='denial-confirmed',authority_id=authority)
+        finally:
+            self.sql('UPDATE identity.operator_authorities SET enabled=true WHERE id=CAST(:id AS uuid)',dict(id=authority))
+            self.record(stage='authority-restore',status='restored',authority_id=authority)
+        assert self.invoke(link,lookup=True).result.target.account_id==account
+    def run(self):
+        self.validate_probe();accounts=self.fixture['retained_accounts'];org,other=self.fixture['org_ids']
+        ids=[a['account_id'] for a in accounts]+[self.fixture['replacement']['account_id']]
+        actors=self.sql('SELECT id::text,kind,actor_key,created_by::text,created_at FROM identity.actor WHERE id=ANY(CAST(:ids AS uuid[])) ORDER BY id',dict(ids=[a['actor_id'] for a in accounts]+[self.fixture['replacement']['actor_id']]))
+        roles=self.sql('SELECT r.id,r.member_id,r.role::text,r.deleted_at FROM identity.member_role r WHERE r.member_id=ANY(CAST(:ids AS bigint[])) ORDER BY r.id',dict(ids=[a['membership_id'] for a in accounts]))
+        assert len(actors)==4 and len(roles)>=3
+        links=[]
+        for account in accounts:
+            person=self.value(account['person_id']);first=self.invoke(person);assert first.result.disposition=='created'
+            assert self.invoke(person,lookup=True)==first and self.invoke(person)==first
+            link=self.value(account['person_id'],{k:account[k] for k in ('account_id','actor_id')})
+            first=self.invoke(link);assert first.result.disposition=='created';assert self.invoke(link,lookup=True)==first
+            links.append(link)
+        replacement=self.fixture['replacement'];link=self.value(replacement['person_id'],{k:replacement[k] for k in ('account_id','actor_id')})
+        assert self.invoke(link).result.target.actor_id==replacement['actor_id']
+        self.checks.append('three-independent-retained-people-and-explicit-replacement-link-distinct-actors')
+        for account in accounts:
+            aid,mid=account['account_id'],account['membership_id']
+            original=self.sql('SELECT id,user_id::text,org_id::text,created_at,created_actor_id::text,revision FROM identity.org_member WHERE id=CAST(:id AS bigint)',dict(id=mid))[0]
+            assert original[1:3]==(aid,org) and original[5]==1
+            expected_roles=[row[0] for row in self.sql('SELECT role::text FROM identity.member_role WHERE member_id=CAST(:id AS bigint) AND deleted_at IS NULL',dict(id=mid))]
+            assert expected_roles and sorted(self.legacy(aid,org,mid))==sorted(expected_roles)
+            assert self.legacy(replacement['account_id'],org,mid)==[]
+            retirement=self.membership('membership.retire',aid,org,membership_id=mid,expected_revision='1')
+            retired=self.invoke(retirement);assert self.invoke(retirement,lookup=True)==retired
+            assert self.legacy(aid,org,mid)==[]
+            claims=self.hook(aid,org);assert claims['member_id'] is None and claims['user_roles']==[] and org not in claims['org_ids']
+            rejoin=self.membership('membership.join',aid,org,expected_previous_membership_id=mid)
+            joined=self.invoke(rejoin);new=joined.result.target.membership_id
+            assert new!=mid and self.invoke(rejoin,lookup=True)==joined
+            stale=deepcopy(rejoin);stale['operation_id']=str(uuid4());self.denied(stale,code='operation_conflict')
+            changed=deepcopy(rejoin);changed['payload']['expected_previous_membership_id']=None;self.denied(changed,code='operation_conflict')
+            retire_new=self.membership('membership.retire',aid,org,membership_id=new,expected_revision='1');self.invoke(retire_new)
+            later=self.membership('membership.join',aid,org,expected_previous_membership_id=new);latest=self.invoke(later)
+            assert self.invoke(rejoin)==joined and self.invoke(retirement)==retired
+            active=self.sql('SELECT id::text FROM identity.org_member WHERE user_id=CAST(:account AS uuid) AND org_id=CAST(:org AS uuid) AND deleted_at IS NULL',dict(account=aid,org=org))
+            assert active==[(latest.result.target.membership_id,)]
+            assert self.legacy(aid,org,mid)==[] and self.legacy(aid,org,latest.result.target.membership_id)==[]
+            claims=self.hook(aid,org);assert str(claims['member_id'])==latest.result.target.membership_id and claims['user_roles']==[]
+            retained=self.sql('SELECT id,user_id::text,org_id::text,created_at,created_actor_id::text,revision FROM identity.org_member WHERE id=CAST(:id AS bigint)',dict(id=mid))[0]
+            assert retained[:5]==original[:5] and retained[5]==2
+        self.checks.append('retire-rejoin-retained-history-old-role-hook-denial-and-delayed-command-replay')
+        race=self.membership('membership.join',accounts[0]['account_id'],other,expected_previous_membership_id=None)
+        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda _:self.invoke(race),range(2)))
+        assert results[0]==results[1]
+        assert self.sql('SELECT count(*) FROM identity.org_member WHERE org_id=CAST(:org AS uuid) AND user_id=CAST(:account AS uuid) AND deleted_at IS NULL',dict(org=other,account=accounts[0]['account_id']))==[(1,)]
+        self.checks.append('concurrent-second-organization-join-one-active-membership')
+        self.revoke_receipt(links[0]);self.checks.append('current-authority-revoke-outcome-denial-and-explicit-restoration')
+        assert actors==self.sql('SELECT id::text,kind,actor_key,created_by::text,created_at FROM identity.actor WHERE id=ANY(CAST(:ids AS uuid[])) ORDER BY id',dict(ids=[a['actor_id'] for a in accounts]+[replacement['actor_id']]))
+        assert roles==self.sql('SELECT r.id,r.member_id,r.role::text,r.deleted_at FROM identity.member_role r WHERE r.member_id=ANY(CAST(:ids AS bigint[])) ORDER BY r.id',dict(ids=[a['membership_id'] for a in accounts]))
+        assert self.sql('SELECT count(*) FROM identity.users WHERE id=ANY(CAST(:ids AS uuid[]))',dict(ids=ids))==[(4,)]
+        assert self.sql('SELECT count(*) FROM identity.member_role WHERE member_id IN (SELECT id FROM identity.org_member WHERE user_id=CAST(:account AS uuid))',dict(account=replacement['account_id']))==[(0,)]
+        self.checks.append('retained-account-actor-role-and-profile-identifiers-preserved-no-replacement-access-inheritance')
+        return dict(status='passed',run_id=APPROVED_RUN,database=self.fixture['database'],checks=self.checks,
+            activation_gate='Access permission consumers and later People/Leave integration remain unqualified and gated',
+            limits=['Root separately proves pre-adoption bootstrap, release failure/retry and provider account deletion.',
+                    'No Access/PtS grant effectiveness or production qualification is inferred.'])
+
+
+def main(argv=None):
+    parser=argparse.ArgumentParser();parser.add_argument('--fixture',required=True);parser.add_argument('--run-id',required=True)
+    parser.add_argument('--port',required=True,type=int);parser.add_argument('--output',required=True);args=parser.parse_args(argv)
+    journal=None
+    try:
+        if not __debug__:raise ValueError('transition_optimized_python_prohibited')
+        fixture=load_fixture(args.fixture,args.run_id,args.port);output=Path(args.output)
+        if output.exists():raise ValueError('transition_output_exists')
+        journal=Journal(str(output)+'.attempts.jsonl');result=Transition(fixture,journal).run()
+        fd=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
+        with os.fdopen(fd,'w') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
+    except Exception as error:
+        diagnostic=safe_diagnostic(error)
+        if journal is not None:journal(dict(stage='transition',status='failed',diagnostic=diagnostic))
+        print(json.dumps(dict(status='failed',code='identity_transition_requires_reconciliation',diagnostic=diagnostic)));return 2
+    finally:
+        if journal is not None:journal.close()
+    print(json.dumps(dict(status='passed',checks=len(result['checks']))));return 0
+
+if __name__=='__main__':raise SystemExit(main())
--- /dev/null
+++ b/services/access/tests/qualify_language_preferences.py
@@ -0,0 +1,156 @@
+"""Explicit disposable Leave language API/PostgreSQL proof, never live discovery."""
+import argparse
+from concurrent.futures import ThreadPoolExecutor
+from hashlib import sha256
+import json
+import os
+from pathlib import Path
+import stat
+import sys
+from unittest.mock import patch
+from uuid import uuid4
+import httpx
+import psycopg
+from psycopg import sql
+from sqlalchemy.engine import make_url
+
+ROOT=Path(__file__).resolve().parents[3]
+sys.path.insert(0,str(ROOT/'services/access'))
+from main import create_app
+from studies_identity import AsyncDatabase
+from fastapi.testclient import TestClient
+RUN='88a737dd-ad7b-429a-a83c-5d103716d659'
+
+def load(path):
+    path=Path(path)
+    if path.is_symlink() or path.parent.is_symlink() or stat.S_IMODE(path.stat().st_mode)!=0o600 or path.stat().st_uid!=os.getuid():raise ValueError('fixture_invalid')
+    value=json.loads(path.read_bytes())
+    if type(value) is not dict or set(value)!={'run_id','database','runtime_url','owner_url','auth_url','anon_key','service_key','accounts'} or value['run_id']!=RUN:raise ValueError('fixture_invalid')
+    if value['auth_url']!='http://127.0.0.1:55581':raise ValueError('fixture_invalid')
+    if type(value['database']) is not str or not value['database'].startswith('idb_88a737ddad7b_'):raise ValueError('fixture_invalid')
+    for key,role in [('runtime_url','identity_preferences_runtime'),('owner_url','identity_migrator')]:
+        url=make_url(value[key])
+        if (url.drivername,url.host,url.port,url.database,url.username,bool(url.query))!=('postgresql','127.0.0.1',55582,value['database'],role,False):raise ValueError('fixture_invalid')
+    if type(value['accounts']) is not dict or set(value['accounts'])!={'a','b'}:raise ValueError('fixture_invalid')
+    for account in value['accounts'].values():
+        if type(account) is not dict or set(account)!={'id','email','password'}:raise ValueError('fixture_invalid')
+    return value
+
+def guard():
+    sys.path.insert(0,str(ROOT/'platform/deployment'))
+    import dev,native_cli
+    source=ROOT/'platform/deployment/environments/leave-local.json';raw=dev.read(source);target=dev.decode(raw);native_cli.validate_target(target)
+    path=native_cli.run_path(target,RUN);native_cli.check_run(path,target,raw,RUN)
+    project=dev.project_identity(target,RUN);network=native_cli.network(target,RUN,False,path)
+    row=dev.decode(native_cli.docker(['container','inspect','supabase_db_'+project],path))[0]
+    if row['State']['Running'] is not True or row['NetworkSettings']['Ports']['5432/tcp']!=[{'HostIp':'127.0.0.1','HostPort':'55582'}] or row['NetworkSettings']['Networks'][project+'-network']['NetworkID']!=network:raise ValueError('native_target_invalid')
+
+def connect(url):return psycopg.connect(url,connect_timeout=3,options='-c statement_timeout=5000 -c lock_timeout=2000')
+
+class Proof:
+    def __init__(self,fixture,output):
+        self.f=fixture;self.output=Path(output);self.checks=[]
+        journal=self.output.with_suffix(self.output.suffix+'.attempts.jsonl')
+        self.fd=os.open(journal,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
+    def record(self,value):os.write(self.fd,(json.dumps(value,sort_keys=True)+'\n').encode());os.fsync(self.fd)
+    def stage(self,label):self.checks.append(label);self.record({'stage':label,'status':'passed'})
+    def count(self):
+        with connect(self.f['owner_url']) as c:
+            return dict(zip(('preferences','outcomes','actors','people','members'),c.execute('SELECT (SELECT count(*) FROM identity.account_language_preference),(SELECT count(*) FROM identity.language_preference_outcome),(SELECT count(*) FROM identity.actor),(SELECT count(*) FROM identity.person),(SELECT count(*) FROM identity.org_member)').fetchone()))
+    def request(self,client,method,headers,body=None,expected=200):
+        self.record({'method':method,'operation_id':body.get('operation_id') if body else None,'expected':expected,'status':'attempting'})
+        r=client.request(method,'/v2/me/preferences/language',headers=headers,json=body) if body is not None else client.request(method,'/v2/me/preferences/language',headers=headers)
+        assert r.status_code==expected,'preference_http_status_'+str(r.status_code)
+        assert r.headers['cache-control']=='private, no-store'
+        self.record({'method':method,'status':'completed','http_status':r.status_code,'operation_id':body.get('operation_id') if body else None})
+        return r.json()
+    def run(self):
+        tokens={}
+        for label,account in self.f['accounts'].items():
+            r=httpx.post(self.f['auth_url']+'/auth/v1/token?grant_type=password',headers={'apikey':self.f['anon_key']},json={'email':account['email'],'password':account['password']},timeout=5)
+            assert r.status_code==200 and r.json()['user']['id']==account['id']
+            tokens[label]=r.json()['access_token']
+        initial=self.count();assert initial['preferences']==0 and initial['outcomes']==0 and initial['people']==0 and initial['members']==0
+        env={'SUPABASE_URL':self.f['auth_url'],'SUPABASE_ANON_KEY':self.f['anon_key'],'IDENTITY_PREFERENCES_SERVICE_KEY':self.f['service_key']}
+        with patch.dict(os.environ,env):
+            with TestClient(create_app(db=object(),preferences_db=AsyncDatabase(self.f['runtime_url']))) as client:
+                headers={name:{'Authorization':'Bearer '+token,'X-Service-Key':self.f['service_key']} for name,token in tokens.items()}
+                a,b=headers['a'],headers['b']
+                assert self.request(client,'GET',a)=={'preferred_locale':'en','revision':'0'}
+                assert self.request(client,'GET',b)=={'preferred_locale':'en','revision':'0'}
+                self.stage('actual-local-auth-and-known-preference-absence')
+                body={'operation_id':str(uuid4()),'expected_revision':'0','preferred_locale':'pt'}
+                assert self.request(client,'PUT',a,body)=={'preferred_locale':'pt','revision':'1'}
+                assert self.request(client,'PUT',a,body)=={'preferred_locale':'pt','revision':'1'}
+                self.request(client,'PUT',a,{**body,'preferred_locale':'en'},409)
+                self.request(client,'PUT',a,{**body,'operation_id':str(uuid4())},409)
+                assert self.request(client,'GET',b)=={'preferred_locale':'en','revision':'0'}
+                for org in (str(uuid4()),str(uuid4())):
+                    assert self.request(client,'GET',{**a,'X-Org-Id':org})=={'preferred_locale':'pt','revision':'1'}
+                self.request(client,'PUT',a,{**body,'account_id':self.f['accounts']['b']['id']},422)
+                self.stage('desired-portuguese-retry-conflict-account-isolation-and-org-independence')
+                race=[{'operation_id':str(uuid4()),'expected_revision':'1','preferred_locale':'pt'} for _ in range(2)]
+                for item in race:self.record({'stage':'race','status':'attempting','operation_id':item['operation_id']})
+                with ThreadPoolExecutor(max_workers=2) as pool:
+                    responses=list(pool.map(lambda item:client.put('/v2/me/preferences/language',headers=a,json=item),race))
+                assert sorted(r.status_code for r in responses)==[200,409]
+                assert self.request(client,'GET',a)=={'preferred_locale':'pt','revision':'2'}
+                self.stage('concurrent-same-revision-one-write')
+                self.failure(client,a)
+                assert self.request(client,'GET',a)=={'preferred_locale':'pt','revision':'2'}
+                # Original outcome remains resolvable after later successful changes.
+                assert self.request(client,'PUT',a,body)=={'preferred_locale':'pt','revision':'1'}
+                self.request(client,'GET',{'Authorization':'Bearer invalid','X-Service-Key':self.f['service_key']},expected=401)
+                self.request(client,'GET',{'Authorization':a['Authorization'],'X-Service-Key':'wrong'},expected=403)
+                self.stage('lost-response-original-outcome-and-current-authentication')
+        self.boundaries()
+        after=self.count();assert after['preferences']==1 and after['outcomes']==2
+        assert all(after[name]==initial[name] for name in ('actors','people','members'))
+        self.stage('no-implicit-person-actor-employment-membership-or-grants')
+        return {'status':'passed','run_id':RUN,'database':self.f['database'],'checks':self.checks,'source_sha256':{str((ROOT/name).relative_to(ROOT)):sha256((ROOT/name).read_bytes()).hexdigest() for name in ('services/access/main.py','services/access/identity_preferences.py','services/access/identity-migrations/versions/0023_language_preferences.py','services/access/tests/qualify_language_preferences.py')}}
+    def failure(self,client,headers):
+        trigger='test_language_failure_'+uuid4().hex[:8]
+        before=self.count();body={'operation_id':str(uuid4()),'expected_revision':'2','preferred_locale':'en'}
+        self.record({'stage':'outcome-failure','operation_id':body['operation_id'],'status':'preparing-trigger','trigger':trigger})
+        with connect(self.f['owner_url']) as c:
+            c.execute(sql.SQL("CREATE FUNCTION identity.{}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION USING ERRCODE='IP999',MESSAGE='synthetic_outcome_failure'; END $$").format(sql.Identifier(trigger)))
+            c.execute(sql.SQL('CREATE TRIGGER {} BEFORE INSERT ON identity.language_preference_outcome FOR EACH STATEMENT EXECUTE FUNCTION identity.{}()').format(sql.Identifier(trigger),sql.Identifier(trigger)))
+        try:
+            value=self.request(client,'PUT',headers,body,503)
+            assert value=={'detail':{'code':'identity.preference_unavailable'}}
+            assert self.count()==before
+        finally:
+            with connect(self.f['owner_url']) as c:
+                c.execute(sql.SQL('DROP TRIGGER {} ON identity.language_preference_outcome').format(sql.Identifier(trigger)))
+                c.execute(sql.SQL('DROP FUNCTION identity.{}()').format(sql.Identifier(trigger)))
+            self.record({'stage':'outcome-failure','status':'trigger-restored','trigger':trigger})
+        self.stage('required-outcome-failure-rolls-back-preference-write')
+    def boundaries(self):
+        for statement in ('SELECT * FROM identity.account_language_preference','SELECT * FROM identity.language_preference_outcome','SELECT * FROM identity.alembic_version','CREATE TABLE identity.forbidden_language_probe(id integer)'):
+            with connect(self.f['runtime_url']) as c:
+                try:c.execute(statement)
+                except psycopg.Error as error:
+                    assert error.sqlstate=='42501';c.rollback()
+                else:raise AssertionError('preference_runtime_permission_denial_missing')
+        with connect(self.f['runtime_url']) as c:
+            c.execute("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',%s,true),set_config('request.jwt.claims',%s,true)",(self.f['accounts']['b']['id'],json.dumps({'sub':self.f['accounts']['a']['id'],'role':'admin'})))
+            assert c.execute('SELECT preferred_locale,revision FROM identity.read_account_language()').fetchone()==('en',0)
+        self.stage('restricted-runtime-denials-and-forged-jwt-cannot-switch-account')
+
+def main():
+    parser=argparse.ArgumentParser();parser.add_argument('--fixture',required=True);parser.add_argument('--output',required=True);args=parser.parse_args()
+    proof=None
+    try:
+        if not __debug__:raise ValueError('optimized_python_prohibited')
+        fixture=load(args.fixture);guard();proof=Proof(fixture,args.output);value=proof.run()
+        with Path(args.output).open('x') as f:json.dump(value,f,indent=2);f.write('\n')
+        Path(args.output).chmod(0o600)
+        print(json.dumps({'status':'passed','checks':len(value['checks'])}));return 0
+    except Exception as error:
+        import traceback
+        if proof is not None:proof.record({'status':'failed','class':type(error).__name__,'locations':[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__) if str(ROOT/'services/access') in f.filename]})
+        print(json.dumps({'status':'failed','code':'language_qualification_requires_reconciliation','class':type(error).__name__}));return 2
+    finally:
+        if proof is not None:os.close(proof.fd)
+
+if __name__=='__main__':raise SystemExit(main())
--- /dev/null
+++ b/services/access/tests/qualify_person_links.py
@@ -0,0 +1,235 @@
+"""Native person/link proof against an explicitly root-prepared disposable fixture.
+
+No credential discovery, infrastructure creation, Auth mutation or reference recording.
+The fixture is private and contains only synthetic retained/recreated cohorts. Root owns
+migration/release transitions and calls this module after independently rehearsing them.
+"""
+import argparse
+from concurrent.futures import ThreadPoolExecutor
+from copy import deepcopy
+from dataclasses import asdict
+from hashlib import sha256
+import json
+import os
+from pathlib import Path
+import stat
+import sys
+import threading
+import traceback
+from uuid import UUID,uuid4
+from sqlalchemy import create_engine,text
+from sqlalchemy.engine import make_url
+from sqlalchemy.pool import NullPool
+
+APPROVED_RUN='88a737dd-ad7b-429a-a83c-5d103716d659'
+APPROVED_PORT=55582
+OWNER=Path(__file__).resolve().parents[1]
+sys.path.insert(0,str(OWNER))
+import identity_operator as operator
+
+
+def load_fixture(path,run_id,port):
+    """Closed caller-selected fixture with exact target/login binding, never discovery."""
+    if run_id!=APPROVED_RUN or type(port) is not int or port!=APPROVED_PORT:
+        raise ValueError('qualification_target_not_approved')
+    path=Path(path).absolute()
+    if path.is_symlink() or path.parent.is_symlink():raise ValueError('qualification_fixture_invalid')
+    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
+    try:
+        info=os.fstat(fd)
+        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o600 or info.st_uid!=os.getuid() or info.st_size>65536:
+            raise ValueError('qualification_fixture_invalid')
+        with os.fdopen(os.dup(fd),'rb') as file:value=json.load(file)
+    finally:os.close(fd)
+    required={'run_id','port','database','owner_url','operator_url','runtime_url','cohorts'}
+    if type(value) is not dict or set(value)!=required or value['run_id']!=str(UUID(run_id)) or value['port']!=port:
+        raise ValueError('qualification_fixture_invalid')
+    for key,login in [('owner_url','identity_migrator'),('operator_url','identity_operator'),('runtime_url','access_runtime')]:
+        url=make_url(value[key])
+        if (url.drivername,url.username,url.host,url.port,url.database,bool(url.query))!=('postgresql',login,'127.0.0.1',port,value['database'],False):
+            raise ValueError('qualification_target_invalid')
+    cohorts=value['cohorts']
+    if type(cohorts) is not dict or set(cohorts)!={'retained','second','recreated','inactive'}:
+        raise ValueError('qualification_cohort_invalid')
+    for cohort in cohorts.values():
+        if type(cohort) is not dict or set(cohort)!={'account_id','actor_id'}:raise ValueError('qualification_cohort_invalid')
+        for item in cohort.values():
+            if type(item) is not str or not UUID(item).int or str(UUID(item))!=item:raise ValueError('qualification_cohort_invalid')
+    if len({c['account_id'] for c in cohorts.values()})!=4 or len({c['actor_id'] for c in cohorts.values()})!=4:
+        raise ValueError('qualification_cohort_invalid')
+    return value
+
+
+def require_permission_denial(connection,statement):
+    """A SQL/constraint/transport failure never proves a privilege boundary."""
+    try:
+        connection.execute(text(statement))
+    except Exception as error:
+        connection.rollback()
+        if getattr(getattr(error,'orig',error),'sqlstate',None)!='42501':
+            raise
+    else:
+        raise AssertionError('qualification_runtime_boundary_failed')
+
+
+class Qualification:
+    def __init__(self,fixture,journal=None):
+        self.fixture=fixture;self.checks=[];self.receipts=[];self.journal=journal
+    def record(self,**value):
+        if self.journal is not None:self.journal(value)
+    def engine(self,key):
+        return create_engine(make_url(self.fixture[key]).set(drivername='postgresql+psycopg'),poolclass=NullPool,
+            hide_parameters=True,connect_args=dict(connect_timeout=3,options='-c statement_timeout=5000 -c lock_timeout=2000'))
+    def sql(self,statement,params=None,key='owner_url'):
+        db=self.engine(key)
+        try:
+            with db.begin() as connection:return connection.execute(text(statement),params or {}).all() if statement.lstrip().upper().startswith('SELECT') else connection.execute(text(statement),params or {})
+        finally:db.dispose()
+    def invoke(self,value,lookup=False,key='operator_url'):
+        reference=dict(stage='outcome' if lookup else 'execute',command=value['command'],operation_id=value['operation_id'],
+            target={name:value['payload'][name] for name in ('account_id','person_id','actor_id') if name in value['payload']},
+            credential_kind=key)
+        self.record(status='attempting',**reference)
+        db=self.engine(key)
+        try:
+            with db.connect() as connection:
+                expected=make_url(self.fixture[key]).username
+                assert tuple(connection.execute(text('SELECT session_user,current_user')).one())==(expected,expected)
+                connection.rollback()
+                if lookup:receipt=operator.outcome(connection,value['operation_id'],command=value['command'],person_id=value['payload']['person_id'],
+                    **(dict(account_id=value['payload']['account_id']) if value['command']=='account.link_person' else {}))
+                else:receipt=operator.execute(connection,json.dumps(value,separators=(',',':')).encode())
+                self.record(status='committed' if receipt is not None else 'unresolved',**reference)
+                return receipt
+        except Exception as error:
+            self.record(status='failed',diagnostic=safe_diagnostic(error),**reference)
+            raise
+        finally:db.dispose()
+    def value(self,person,cohort=None):
+        return dict(schema_version=1,operation_id=str(uuid4()),command='person.create' if cohort is None else 'account.link_person',
+            scope=dict(kind='platform'),payload=dict(person_id=person,expected_absent=True,**(cohort or {})),
+            reason_code='synthetic_fixture',evidence_ref='synthetic:person-proof')
+    def denied(self,value,key='operator_url',code=None,lookup=False):
+        try:self.invoke(value,lookup,key)
+        except operator.OperatorError as error:
+            if code is not None:assert error.code==code,error.code
+            return error.code
+        raise AssertionError('qualification_expected_denial')
+    def state(self):
+        self.record(stage='state-counts',status='attempting')
+        # Compact IDs/evidence only; no profile, documents or credentials in output.
+        return {table:self.sql('SELECT count(*) FROM identity.'+table)[0][0] for table in ('person','account_person','actor','account_actor','org_member','operation_outcome','business_event')}
+    def run(self):
+        before=self.state();person=str(uuid4());create=self.value(person)
+        receipt=self.invoke(create);assert receipt.result.disposition=='created'
+        assert self.invoke(create)==receipt and self.invoke(create,True)==receipt
+        unchanged=deepcopy(create);unchanged['operation_id']=str(uuid4())
+        assert self.invoke(unchanged).result.disposition=='unchanged'
+        changed=deepcopy(create);changed['payload']['person_id']=str(uuid4())
+        self.denied(changed,code='operation_conflict')
+        wrong=deepcopy(create);wrong['payload']['person_id']=str(uuid4())
+        assert self.invoke(wrong,True) is None
+        self.checks.append('person-create-independent-exact-retry-changed-retry-and-targeted-outcome')
+        cohorts=self.fixture['cohorts'];links=[]
+        for name in ('retained','second','recreated'):
+            value=self.value(person,cohorts[name]);receipt=self.invoke(value)
+            assert receipt.result.target.actor_id==cohorts[name]['actor_id'] and receipt.result.disposition=='created'
+            assert self.invoke(value)==receipt and self.invoke(value,True)==receipt
+            unchanged=deepcopy(value);unchanged['operation_id']=str(uuid4());unchanged['payload'].pop('expected_absent');unchanged['payload']['expected_revision']='1'
+            assert self.invoke(unchanged).result.disposition=='unchanged'
+            stale=deepcopy(unchanged);stale['operation_id']=str(uuid4());stale['payload']['expected_revision']='2'
+            self.denied(stale,code='operation_conflict')
+            changed=deepcopy(value);changed['payload']['person_id']=str(uuid4())
+            self.denied(changed,code='operation_conflict')
+            changed['operation_id']=str(uuid4());self.denied(changed,code='operation_conflict')
+            actor=deepcopy(value);actor['operation_id']=str(uuid4());actor['payload']['actor_id']=cohorts['inactive']['actor_id']
+            self.denied(actor,code='operation_conflict')
+            links.append(value);self.receipts.append(asdict(receipt))
+        self.checks.append('same-person-separate-account-actors-retained-history-and-no-conflicting-relink')
+        inactive=self.value(person,cohorts['inactive']);self.denied(inactive,code='operation_conflict')
+        runtime=self.value(str(uuid4()));self.denied(runtime,key='runtime_url',code='access_denied')
+        self.denied(links[0],key='runtime_url',code='access_denied',lookup=True)
+        self.checks.append('inactive-account-and-runtime-command-and-outcome-denied')
+        race=self.value(str(uuid4()))
+        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda _:self.invoke(race),range(2)))
+        assert results[0]==results[1]
+        self.checks.append('concurrent-identical-command-one-outcome-event')
+        after=self.state()
+        assert all(after[k]==before[k] for k in ('actor','account_actor','org_member'))
+        assert after['person']==before['person']+2 and after['account_person']==before['account_person']+3
+        self.checks.append('no-actor-member-or-other-owner-effects')
+        self.boundaries()
+        return dict(status='passed',run_id=self.fixture['run_id'],database=self.fixture['database'],checks=self.checks,
+            receipts=self.receipts,source_sha256={str(path.relative_to(OWNER)):sha256(path.read_bytes()).hexdigest() for path in
+             [Path(__file__),OWNER/'identity_operator.py',OWNER/'identity_operator_input.py',OWNER/'operator_cli.py',OWNER/'identity-migrations/versions/0022_person_links.py']})
+    def boundaries(self):
+        statements=['SELECT * FROM identity.person','SELECT * FROM identity.account_person','SELECT * FROM identity.operation_outcome',
+            'SELECT * FROM identity.business_event','SELECT * FROM identity.alembic_version','CREATE TABLE identity.forbidden_person_probe(id integer)',
+            'INSERT INTO identity.person(id,created_by,updated_by) VALUES (gen_random_uuid(),gen_random_uuid(),gen_random_uuid())']
+        for index,statement in enumerate(statements):
+            self.record(stage='runtime-denial',probe=index,status='attempting')
+            db=self.engine('runtime_url')
+            try:
+                with db.connect() as connection:
+                    require_permission_denial(connection,statement)
+            finally:db.dispose()
+        for name in ('retained','second','recreated'):
+            self.record(stage='own-person-projection',cohort=name,status='attempting')
+            account=self.fixture['cohorts'][name]['account_id'];db=self.engine('runtime_url')
+            try:
+                with db.begin() as connection:
+                    connection.execute(text("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',:account,true)"),dict(account=account))
+                    rows=connection.execute(text('SELECT account_id::text,actor_id::text,person_id::text FROM identity.current_account_person()')).all()
+                    assert len(rows)==1 and rows[0][0]==account and rows[0][1]==self.fixture['cohorts'][name]['actor_id']
+            finally:db.dispose()
+        self.checks.append('restricted-runtime-no-raw-rows-ledger-or-ddl-and-own-person-projection')
+
+
+def safe_diagnostic(error):
+    """Selected source locations/codes only; never exception text, SQL or parameters."""
+    frames=traceback.extract_tb(error.__traceback__)
+    locations=[dict(file=Path(frame.filename).name,line=frame.lineno) for frame in frames
+        if Path(frame.filename).resolve().is_relative_to(OWNER)]
+    result=dict(locations=locations)
+    if isinstance(error,operator.OperatorError):result['code']=error.code
+    state=getattr(getattr(error,'orig',error),'sqlstate',None)
+    if isinstance(state,str) and len(state)==5 and state.isascii() and state.isalnum():result['sqlstate']=state
+    return result
+
+
+class Journal:
+    """Private durable attempt references, written before calling a mutating command."""
+    def __init__(self,path):
+        self.lock=threading.Lock()
+        self.fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
+    def __call__(self,value):
+        encoded=(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()
+        with self.lock:
+            with os.fdopen(os.dup(self.fd),'ab') as stream:
+                stream.write(encoded);stream.flush();os.fsync(stream.fileno())
+    def close(self):os.close(self.fd)
+
+
+def main(argv=None):
+    parser=argparse.ArgumentParser();parser.add_argument('--fixture',required=True);parser.add_argument('--run-id',required=True)
+    parser.add_argument('--port',required=True,type=int);parser.add_argument('--output',required=True);args=parser.parse_args(argv)
+    journal=None
+    try:
+        if not __debug__:raise ValueError('qualification_optimized_python_prohibited')
+        fixture=load_fixture(args.fixture,args.run_id,args.port)
+        output=Path(args.output)
+        if output.exists():raise ValueError('qualification_output_exists')
+        journal=Journal(str(output)+'.attempts.jsonl')
+        result=Qualification(fixture,journal).run()
+        with output.open('x') as stream:json.dump(result,stream,indent=2,sort_keys=True,default=str);stream.write('\n')
+        output.chmod(0o600)
+    except Exception as error:
+        diagnostic=safe_diagnostic(error)
+        if journal is not None:journal(dict(stage='qualification',status='failed',diagnostic=diagnostic))
+        print(json.dumps(dict(status='failed',code='person_qualification_failed_requires_reconciliation',diagnostic=diagnostic)))
+        return 2
+    finally:
+        if journal is not None:journal.close()
+    print(json.dumps(dict(status='passed',checks=len(result['checks']))));return 0
+
+if __name__=='__main__':raise SystemExit(main())
--- a/services/access/tests/test_check_reader_bridge.py
+++ b/services/access/tests/test_check_reader_bridge.py
@@ -61,8 +61,18 @@
     with pytest.raises(b.BaselineError,match='identity_unknown_history'):
         b.verify_owned_postcondition(object(),require_head=True)
     monkeypatch.setattr(b,'verify_owned_history',lambda c:b.STUDIES_SETUP_REVISION)
+    b.verify_owned_postcondition(object())
+    assert seen[-1]=='studies_setup'
+    with pytest.raises(b.BaselineError,match='identity_unknown_history'):
+        b.verify_owned_postcondition(object(),require_head=True)
+    monkeypatch.setattr(b,'verify_owned_history',lambda c:b.PERSON_LINKS_REVISION)
+    b.verify_owned_postcondition(object())
+    assert seen[-1]=='person_links'
+    with pytest.raises(b.BaselineError,match='identity_unknown_history'):
+        b.verify_owned_postcondition(object(),require_head=True)
+    monkeypatch.setattr(b,'verify_owned_history',lambda c:b.PREFERENCES_REVISION)
     b.verify_owned_postcondition(object(),require_head=True)
-    assert seen[-1]=='studies_setup'
+    assert seen[-1]=='language_preferences'
 
 
 @pytest.mark.parametrize('defect', [None, 'migration', 'missing_reference', 'modified_reference', 'source_pins'])
--- a/services/access/tests/test_identity_operator.py
+++ b/services/access/tests/test_identity_operator.py
@@ -104,7 +104,7 @@
     assert error.value.code=='isolation_unsupported' and not c.calls
 
 
-@pytest.mark.parametrize('state,code',[('IC001','operation_busy'),('55P03','operation_unavailable'),('57014','operation_unavailable'),('IC002','access_denied'),('IC003','operation_conflict'),('IC004','operation_verification_unavailable'),('XX000','operation_unavailable')])
+@pytest.mark.parametrize('state,code',[('IC001','operation_busy'),('55P03','operation_unavailable'),('57014','operation_unavailable'),('IC002','access_denied'),('42501','access_denied'),('IC003','operation_conflict'),('IC004','operation_verification_unavailable'),('XX000','operation_unavailable')])
 def test_only_exact_outcome_wait_is_busy_and_no_error_chain(state,code):
     import identity_operator as o
     class DriverError(RuntimeError):sqlstate=state
--- /dev/null
+++ b/services/access/tests/test_identity_transition.py
@@ -0,0 +1,47 @@
+"""Fixture boundaries and authority-restoration control flow, no native DB proof."""
+from pathlib import Path
+import sys
+import json
+from uuid import uuid4
+import pytest
+sys.path.insert(0,str(Path(__file__).resolve().parent))
+import qualify_identity_transition as q
+
+
+def fixture():
+    accounts=[dict(account_id=str(uuid4()),person_id=str(uuid4()),membership_id=str(i+1)) for i in range(3)]
+    for account in accounts:account['actor_id']=account['account_id']
+    value=dict(run_id=q.APPROVED_RUN,port=q.APPROVED_PORT,database='synthetic_transition',org_ids=[str(uuid4()),str(uuid4())],retained_accounts=accounts,
+        replacement=dict(account_id=str(uuid4()),actor_id=str(uuid4()),person_id=accounts[2]['person_id']),receipt_authority_id=str(uuid4()))
+    for key,login in [('owner_url','identity_migrator'),('operator_url','identity_operator'),('runtime_url','access_runtime'),('legacy_probe_url','identity_legacy_probe_runtime')]:
+        value[key]=f'postgresql://{login}:synthetic@127.0.0.1:55582/synthetic_transition'
+    return value
+
+
+@pytest.mark.parametrize('defect',[None,'extra','actor','replacement','run','port','login','member','person'])
+def test_transition_fixture_is_closed_and_fixed_to_approved_leave(tmp_path,defect):
+    value=fixture();run=q.APPROVED_RUN;port=q.APPROVED_PORT
+    if defect=='extra':value['discover']=True
+    elif defect=='actor':value['retained_accounts'][0]['actor_id']=str(uuid4())
+    elif defect=='replacement':value['replacement']['person_id']=str(uuid4())
+    elif defect=='run':run=value['run_id']=str(uuid4())
+    elif defect=='port':port=value['port']=55482
+    elif defect=='login':value['legacy_probe_url']=value['legacy_probe_url'].replace('identity_legacy_probe_runtime','postgres')
+    elif defect=='member':value['retained_accounts'][0]['membership_id']='01'
+    elif defect=='person':value['retained_accounts'][1]['person_id']=value['retained_accounts'][0]['person_id']
+    path=tmp_path/'private.json';path.write_text(json.dumps(value));path.chmod(0o600)
+    if defect:
+        with pytest.raises(ValueError):q.load_fixture(path,run,port)
+    else:assert q.load_fixture(path,run,port)==value
+
+
+def test_authority_restore_occurs_when_denial_assertion_fails(monkeypatch):
+    value=fixture();runner=q.Transition(value);seen=[]
+    account=value['retained_accounts'][0]['account_id'];link=runner.value(value['retained_accounts'][0]['person_id'],dict(account_id=account,actor_id=account))
+    def sql(statement,params=None,key='owner_url'):
+        seen.append(statement)
+        if statement.startswith('SELECT'):return [('identity_operator','account.link_person','platform',None,account,True)]
+    def denied(*args,**kwargs):raise AssertionError('synthetic unexpected lookup success')
+    monkeypatch.setattr(runner,'sql',sql);monkeypatch.setattr(runner,'denied',denied)
+    with pytest.raises(AssertionError,match='unexpected lookup success'):runner.revoke_receipt(link)
+    assert 'enabled=false' in seen[1] and 'enabled=true' in seen[2]
--- /dev/null
+++ b/services/access/tests/test_language_preferences.py
@@ -0,0 +1,87 @@
+"""Own-account language HTTP contract; PostgreSQL effects are qualified separately."""
+import sys
+from pathlib import Path
+from uuid import UUID
+from contextlib import asynccontextmanager
+import pytest
+from fastapi.testclient import TestClient
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
+from main import create_app
+
+ACCOUNT=UUID('11111111-1111-4111-8111-111111111111')
+HEADERS={'Authorization':'Bearer synthetic','X-Service-Key':'synthetic-preferences-key'}
+BODY={'operation_id':'22222222-2222-4222-8222-222222222222','expected_revision':'0','preferred_locale':'pt'}
+
+class Rows:
+    def __init__(self,row):self.row=row
+    def mappings(self):return self
+    def one_or_none(self):return self.row
+
+class Database:
+    def __init__(self,row=None,fail_commit=False):
+        self.row=row or {'preferred_locale':'pt','revision':1};self.calls=[];self.fail_commit=fail_commit;self.committed=False
+    @asynccontextmanager
+    async def begin(self,deadline):
+        yield self
+        if self.fail_commit:raise OSError('synthetic-sensitive-commit-details')
+        self.committed=True
+    async def execute(self,statement,parameters=None):
+        self.calls.append((str(statement),parameters))
+        return Rows(self.row)
+
+def client(monkeypatch,db=None,account=ACCOUNT):
+    monkeypatch.setenv('IDENTITY_PREFERENCES_SERVICE_KEY',HEADERS['X-Service-Key'])
+    return TestClient(create_app(db=object(),authenticate=lambda token:account,preferences_db=db))
+
+def test_read_is_bound_to_verified_account_and_private(monkeypatch):
+    db=Database();c=client(monkeypatch,db);r=c.get('/v2/me/preferences/language',headers=HEADERS)
+    assert r.status_code==200 and r.json()=={'preferred_locale':'pt','revision':'1'}
+    assert r.headers['cache-control']=='private, no-store'
+    assert any(params and params.get('account')==str(ACCOUNT) for _,params in db.calls)
+    assert db.committed
+
+def test_write_accepts_desired_portuguese_without_org_or_person(monkeypatch):
+    db=Database();r=client(monkeypatch,db).put('/v2/me/preferences/language',headers=HEADERS,json=BODY)
+    assert r.status_code==200 and r.json()['preferred_locale']=='pt'
+    assert any('set_account_language' in sql for sql,_ in db.calls)
+    assert db.committed
+
+@pytest.mark.parametrize('patch',[{'account_id':str(ACCOUNT)},{'org_id':str(ACCOUNT)},{'preferred_locale':'pt-BR'},{'preferred_locale':'PT'},{'expected_revision':0},{'expected_revision':'01'},{'expected_revision':'9223372036854775808'},{'operation_id':'00000000-0000-0000-0000-000000000000'}])
+def test_closed_write_contract_rejects_overrides_and_invalid_values(monkeypatch,patch):
+    db=Database();r=client(monkeypatch,db).put('/v2/me/preferences/language',headers=HEADERS,json={**BODY,**patch})
+    assert r.status_code==422 and r.json()=={'detail':{'code':'identity.preference_invalid'}}
+    assert not db.calls
+
+def test_commit_failure_never_acknowledges_or_reports_absence(monkeypatch):
+    r=client(monkeypatch,Database(fail_commit=True)).put('/v2/me/preferences/language',headers=HEADERS,json=BODY)
+    assert r.status_code==503 and r.json()=={'detail':{'code':'identity.preference_unavailable'}}
+    assert 'sensitive' not in r.text
+
+def test_missing_database_is_unavailable(monkeypatch):
+    r=client(monkeypatch).get('/v2/me/preferences/language',headers=HEADERS)
+    assert r.status_code==503 and 'preferred_locale' not in r.json()
+
+@pytest.mark.parametrize('headers',[{}, {'Authorization':'Bearer synthetic'},{**HEADERS,'X-Service-Key':'wrong'}])
+def test_service_and_user_context_are_required(monkeypatch,headers):
+    db=Database();r=client(monkeypatch,db).get('/v2/me/preferences/language',headers=headers)
+    assert r.status_code in (401,403) and not db.calls
+
+def test_duplicate_and_oversize_payloads_fail_safely(monkeypatch):
+    db=Database();c=client(monkeypatch,db)
+    for body in ('{"preferred_locale":"en","preferred_locale":"pt"}', 'x'*2049):
+        r=c.put('/v2/me/preferences/language',headers=HEADERS,content=body)
+        assert r.status_code==422 and 'x'*20 not in r.text
+    assert not db.calls
+
+def test_malformed_database_result_is_unavailable(monkeypatch):
+    r=client(monkeypatch,Database({'preferred_locale':'secret-value','revision':1})).get('/v2/me/preferences/language',headers=HEADERS)
+    assert r.status_code==503 and 'secret-value' not in r.text
+
+def test_openapi_requires_both_credentials_and_declares_wire_types(monkeypatch):
+    schema=client(monkeypatch).get('/openapi.json').json()
+    for method in ('get','put'):
+        operation=schema['paths']['/v2/me/preferences/language'][method]
+        assert operation['security']==[{'IdentityPreferenceBearer':[],'IdentityPreferenceServiceKey':[]}]
+        assert operation['responses']['200']['content']['application/json']['schema']['$ref'].endswith('/LanguagePreference')
+    body=schema['paths']['/v2/me/preferences/language']['put']['requestBody']['content']['application/json']['schema']
+    assert body['additionalProperties'] is False and body['properties']['preferred_locale']['enum']==['en','pt']
--- /dev/null
+++ b/services/access/tests/test_person_links.py
@@ -0,0 +1,173 @@
+"""Closed person commands, canonical identity and compact recovery contracts."""
+import sys
+from pathlib import Path
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
+import json
+from copy import deepcopy
+from datetime import datetime,timezone
+import pytest
+import identity_operator_input as inputs
+import identity_operator as operator
+
+PERSON='b232820e-f9e0-4f63-a218-9215d4d09b43'
+ACCOUNT='091580ed-ed07-4403-aec3-dcbe619acc63'
+ACTOR='440ae776-06d3-4fbb-99cc-1dc1b64a4810'
+OP='1c2aef61-94d6-4718-bd8b-570033b2ce8c'
+def document(link=False):
+    return dict(schema_version=1,operation_id=OP,command='account.link_person' if link else 'person.create',scope=dict(kind='platform'),payload=dict(person_id=PERSON,**(dict(account_id=ACCOUNT,actor_id=ACTOR) if link else {}),expected_absent=True),reason_code='synthetic_fixture',evidence_ref='fixture:verified')
+
+@pytest.mark.parametrize('link',[False,True])
+def test_person_commands_have_closed_typed_canonical_models(link):
+    value=document(link)
+    command=inputs.parse_command(json.dumps(value).encode())
+    assert command.command==value['command']
+    alias=deepcopy(value);alias['payload']['person_id']=PERSON.upper()
+    assert operator.canonical_command(inputs.parse_command(json.dumps(alias).encode()))==operator.canonical_command(command)
+
+@pytest.mark.parametrize('defect',['extra','zero','org','evidence','expected','both'])
+def test_invalid_person_links_are_refused(defect):
+    value=document(True)
+    if defect=='extra':value['payload']['email']='private@example.invalid'
+    elif defect=='zero':value['payload']['person_id']='00000000-0000-0000-0000-000000000000'
+    elif defect=='org':value['scope']=dict(kind='organization',org_id=PERSON)
+    elif defect=='evidence':value.pop('evidence_ref')
+    elif defect=='expected':value['payload'].pop('expected_absent')
+    elif defect=='both':value['payload']['expected_revision']='1'
+    with pytest.raises(inputs.CommandValidationError):inputs.parse_command(json.dumps(value).encode())
+
+def test_link_explicit_revision_is_decimal_string():
+    value=document(True);value['payload'].pop('expected_absent');value['payload']['expected_revision']='1'
+    assert inputs.parse_command(json.dumps(value).encode()).payload.expected_revision=='1'
+    value['payload']['expected_revision']=1
+    with pytest.raises(inputs.CommandValidationError):inputs.parse_command(json.dumps(value).encode())
+
+@pytest.mark.parametrize('link',[False,True])
+def test_person_receipts_are_typed_and_fail_closed(link):
+    target=dict(person_id=PERSON,**(dict(account_id=ACCOUNT,actor_id=ACTOR) if link else {}))
+    result=dict(target=target,disposition='created',revision='1',event_id=OP)
+    receipt=operator._receipt((result,1,1,datetime.now(timezone.utc)),OP,'account.link_person' if link else 'person.create')
+    assert receipt.result.target.person_id==PERSON
+    result['target']['email']='private@example.invalid'
+    with pytest.raises(operator.OperatorError):operator._receipt((result,1,1,datetime.now(timezone.utc)),OP,'account.link_person' if link else 'person.create')
+
+@pytest.mark.parametrize('link',[False,True])
+def test_execute_and_lookup_keep_exact_person_target(link):
+    from test_identity_operator import Connection
+    value=document(link)
+    target=dict(person_id=PERSON,**(dict(account_id=ACCOUNT,actor_id=ACTOR) if link else {}))
+    class PersonConnection(Connection):
+        def one_or_none(self):
+            return dict(target=target,disposition='created',revision='1',event_id=OP),1,1,datetime.now(timezone.utc)
+    connection=PersonConnection()
+    receipt=operator.execute(connection,json.dumps(value).encode())
+    assert connection.committed and receipt.result.command==value['command']
+    assert ('identity.link_person' if link else 'identity.create_person') in connection.calls[-1][0]
+    lookup=PersonConnection()
+    assert operator.outcome(lookup,OP,command=value['command'],person_id=PERSON,**(dict(account_id=ACCOUNT) if link else {})).result==receipt.result
+    assert lookup.calls[-1][1]['person']==PERSON
+    with pytest.raises(operator.OperatorError):operator.outcome(PersonConnection(),OP,command=value['command'],person_id=None)
+
+@pytest.mark.parametrize('link',[False,True])
+def test_cli_execute_and_scoped_outcome_transport(link,tmp_path,monkeypatch,capsys):
+    import operator_cli as cli
+    from types import SimpleNamespace
+    value=document(link);path=tmp_path/'command.json';path.write_text(json.dumps(value))
+    monkeypatch.setattr(cli,'load_target',lambda _:SimpleNamespace(path=tmp_path/'target.json'))
+    sent=[]
+    monkeypatch.setattr(cli,'dispatch',lambda request:sent.append(request) or json.dumps(dict(operation_id=OP,status='unresolved')).encode())
+    assert cli.main(['execute','--owner','identity','--target','prepared','--command-file',str(path)])==2
+    assert sent[-1][2]==json.dumps(value)
+    assert json.loads(capsys.readouterr().out)['status']=='unresolved'
+    args=['outcome','--owner','identity','--target','prepared','--command',value['command'],'--operation-id',OP,'--person-id',PERSON]
+    if link:args+=['--account-id',ACCOUNT]
+    assert cli.main(args)==2
+    assert sent[-1][2]==dict(command=value['command'],person_id=PERSON,**(dict(account_id=ACCOUNT) if link else {}))
+    assert json.loads(capsys.readouterr().out)['status']=='unresolved'
+
+@pytest.mark.parametrize('defect',[None,'extra','login','port','database','cohort','run'])
+def test_native_qualifier_requires_explicit_bound_private_fixture(tmp_path,defect):
+    import qualify_person_links as qualifier
+    run='88a737dd-ad7b-429a-a83c-5d103716d659'
+    value=dict(run_id=run,port=55582,database='synthetic',
+        owner_url='postgresql://identity_migrator:synthetic@127.0.0.1:55582/synthetic',
+        operator_url='postgresql://identity_operator:synthetic@127.0.0.1:55582/synthetic',
+        runtime_url='postgresql://access_runtime:synthetic@127.0.0.1:55582/synthetic',
+        cohorts={name:dict(account_id=str(__import__('uuid').uuid4()),actor_id=str(__import__('uuid').uuid4())) for name in ('retained','second','recreated','inactive')})
+    if defect=='extra':value['discover']=True
+    elif defect=='login':value['owner_url']=value['owner_url'].replace('identity_migrator','postgres')
+    elif defect=='port':value['operator_url']=value['operator_url'].replace('55582','55583')
+    elif defect=='database':value['runtime_url']=value['runtime_url'].replace('/synthetic','/foreign')
+    elif defect=='cohort':value['cohorts']['second']=value['cohorts']['retained']
+    elif defect=='run':value['run_id']=PERSON
+    path=tmp_path/'private.json';path.write_text(json.dumps(value));path.chmod(0o600)
+    if defect:
+        with pytest.raises(ValueError):qualifier.load_fixture(path,run,55582)
+    else:assert qualifier.load_fixture(path,run,55582)==value
+
+@pytest.mark.parametrize('run,port',[(PERSON,55582),('88a737dd-ad7b-429a-a83c-5d103716d659',55482)])
+def test_native_qualifier_refuses_caller_selected_foreign_target(tmp_path,run,port):
+    import qualify_person_links as qualifier
+    value=dict(run_id=run,port=port,database='synthetic',
+        owner_url=f'postgresql://identity_migrator:synthetic@127.0.0.1:{port}/synthetic',
+        operator_url=f'postgresql://identity_operator:synthetic@127.0.0.1:{port}/synthetic',
+        runtime_url=f'postgresql://access_runtime:synthetic@127.0.0.1:{port}/synthetic',
+        cohorts={name:dict(account_id=str(__import__('uuid').uuid4()),actor_id=str(__import__('uuid').uuid4())) for name in ('retained','second','recreated','inactive')})
+    path=tmp_path/'private.json';path.write_text(json.dumps(value));path.chmod(0o600)
+    with pytest.raises(ValueError):qualifier.load_fixture(path,run,port)
+
+@pytest.mark.parametrize('state',['42501','42601','23503',None])
+def test_native_permission_oracle_requires_insufficient_privilege(state):
+    import qualify_person_links as qualifier
+    from types import SimpleNamespace
+    failure=RuntimeError('synthetic database error');failure.orig=SimpleNamespace(sqlstate=state)
+    class Connection:
+        rolled=False
+        def execute(self,*args):raise failure
+        def rollback(self):self.rolled=True
+    connection=Connection()
+    if state=='42501':
+        qualifier.require_permission_denial(connection,'SELECT * FROM identity.person')
+        assert connection.rolled
+    else:
+        with pytest.raises(RuntimeError) as error:qualifier.require_permission_denial(connection,'SELECT * FROM identity.person')
+        assert error.value is failure and connection.rolled
+
+def test_native_permission_oracle_refuses_unexpected_success():
+    import qualify_person_links as qualifier
+    class Connection:
+        def execute(self,*args):return self
+    with pytest.raises(AssertionError,match='qualification_runtime_boundary_failed'):
+        qualifier.require_permission_denial(Connection(),'SELECT * FROM identity.person')
+
+
+def test_native_diagnostics_do_not_expose_exception_text_or_parameters():
+    import qualify_person_links as qualifier
+    failure=operator.OperatorError('operation_unavailable',OP)
+    try:raise failure
+    except operator.OperatorError as error:diagnostic=qualifier.safe_diagnostic(error)
+    assert diagnostic['code']=='operation_unavailable'
+    assert all(set(location)=={'file','line'} for location in diagnostic['locations'])
+    try:raise RuntimeError('PRIVATE SQL VALUES postgresql://secret@host/database')
+    except RuntimeError as error:diagnostic=qualifier.safe_diagnostic(error)
+    assert 'PRIVATE' not in json.dumps(diagnostic) and 'secret' not in json.dumps(diagnostic)
+
+
+def test_native_journal_is_private_durable_and_never_overwrites(tmp_path):
+    import qualify_person_links as qualifier
+    path=tmp_path/'attempts.jsonl';journal=qualifier.Journal(path)
+    reference=dict(stage='execute',command='person.create',operation_id=OP,target=dict(person_id=PERSON),status='attempting')
+    journal(reference)
+    assert json.loads(path.read_text())==reference and path.stat().st_mode & 0o777==0o600
+    journal.close()
+    with pytest.raises(FileExistsError):qualifier.Journal(path)
+
+
+def test_native_operation_reference_is_recorded_before_connection_failure(monkeypatch):
+    import qualify_person_links as qualifier
+    records=[];runner=qualifier.Qualification({},records.append)
+    def unavailable(key):raise RuntimeError('PRIVATE connection material')
+    monkeypatch.setattr(runner,'engine',unavailable)
+    with pytest.raises(RuntimeError):runner.invoke(document(True))
+    assert records==[dict(stage='execute',command='account.link_person',operation_id=OP,
+        target=dict(account_id=ACCOUNT,person_id=PERSON,actor_id=ACTOR),credential_kind='operator_url',status='attempting')]
+    assert 'PRIVATE' not in json.dumps(records)
--- /dev/null
+++ b/services/access/tools/prepare_identity_preferences_role.sql
@@ -0,0 +1,11 @@
+-- Explicit true-administrator preparation on an authorized target; no default password.
+-- Existing names refuse. No grants, memberships, mappings, users or app authority.
+BEGIN;
+DO $preferences_admin$
+BEGIN
+ IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=current_user AND rolsuper) THEN
+  RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_preferences_preparation_admin_required';END IF;
+END $preferences_admin$;
+CREATE ROLE identity_preferences_runtime LOGIN NOINHERIT NOSUPERUSER NOCREATEDB
+ NOCREATEROLE NOREPLICATION NOBYPASSRLS;
+COMMIT;
`. Read that file — it is the content under review.

Do not invoke any skill, and do not spawn subagents of your own — you are the reviewer. If the instruction file is unreadable, report that exact failure and stop. Return your findings as text in your final message; do not route them through any findings-reporting tool the host may offer.
