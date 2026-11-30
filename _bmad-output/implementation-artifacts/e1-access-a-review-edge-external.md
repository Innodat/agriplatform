Read `
# Edge Case Hunter Review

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

claims_file (leave unread until your instructions call for it): 
---
title: 'E1-ACCESS-A: Complete controlled account capability grants'
type: feature
created: '2026-10-26'
status: in-review
route: dispatch
baseline_commit: cd41aea6b72593c9352e3cd67845df7e2fdce70f
review_loop_iteration: 0
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/development/migration-verification.md'
---

<frozen-after-approval reason="user-approved Leave implementation, epic-level reviews and next ACCESS-A">

## Intent

Complete ACCESS-A's controlled provisioning using the delivered registry and organization
commands. Add general account-capability assignment/revocation, retaining independent
organization grants. Correct Access's own locked container inputs and prove the approved
synthetic adoption/recovery path. Runtime enforcement remains ACCESS-B.

## Boundaries & Constraints

Always use existing closed operator envelope, original-login exact command/app/account
authority, server attribution, positive decimal-string revisions, atomic local outcomes
and events, controlled additive migrations and actual restricted native proof. PtS
capabilities are account-scoped; Leave capabilities remain organization-scoped.

Never change historical migrations/references, mutate shared KDG/live accounts, union
legacy organization grants, invent membership/person/employment, expose a setup HTTP API,
change Studies enrollment, activate consumers, introduce generic import/authorization
frameworks, change root dependencies, commit or operate remotely. Preserve dirty work.

</frozen-after-approval>

## Code Map

- Authority: epics.md ACCESS-A3520–3617 plus later PtS amendments; accepted account
  design: `platform/docs/architecture/contracts/application-admission-and-discovery.md`
  559–637; command catalogue: `e1-controlled-provisioning-and-evidence.md`107–117.
- `services/access/migrations/versions/0003_registry_storage.py` through0014: delivered
  registry/organization commands and evidence guards; credit and preserve.0016 Studies
  grant is a separate fixed capability, not general account administration.
- `services/access/access_operator_input.py`, `access_operator.py`, `operator_cli.py`:
  extend existing typed parsing/canonical results/worker and exact outcome selectors.
- `services/access/identity-migrations/versions/0018_account_actor_ensure.py` and0019:
  private Auth/profile verification and protected setup pattern. Existing own-account
  projection is not arbitrary target setup; do not forge user context to reuse it.
- `services/access/migrations/access_baseline.py`, Identity `identity_baseline.py`:
  preserve predecessor/source/role guards; append new-head checks without weakening old
  recognition. New references require independent root rollback-only rehearsal.
- `services/access/pyproject.toml`, `uv.lock`: approved independent Python3.15 baseline.
  Dockerfile incorrectly installs PtS requirements under Python3.12. Reuse proven offline
  interpreter-carrier packaging semantics from public-service templates, owner locally;
  never hand-edit generated templates/artifacts or install dependencies into root.

## Tasks & Acceptance

- [x] `services/access/tests/test_account_grants.py` -- first observe valid planned
  commands rejected; add focused typed/receipt/context/conflict/worker protection.
- [x] `services/access/identity-migrations/versions/0024_account_grant_target.py` and
  owner catalog helper -- private `identity.account_grant_target(uuid)` returns exact
  account_id/actor_id for live Auth/profile and stable account-kind actor. Existing
  identity_account_verification_owner, Auth id/deleted_at access; add only required
  Identity column reads/policies. EXECUTE only access_command_owner; setup context has
  absent app.account_id/org_id, nonnil server executor and exact app.target_account_id.
- [x] `services/access/migrations/versions/0017_account_grants.py` and catalog support --
  separate account_grants, local scope-correct permission FK, revision/revocation and
  server UTC actor provenance; protected account_grant.assign/revoke and scoped outcome.
- [x] Existing parser/adapter/CLI -- assign create requires account_id/permission and
  expected_absent; update additionally exact grant_id/current expected_revision. Revoke
  requires exact grant_id/account_id/permission/revision. Platform scope; no actor/org/
  membership override. UUID grant IDs; same typed compact result plus event reference.
- [x] `services/access/tests/qualify_account_grants.py` -- consume root-prepared private
  explicit Leave fixture; no discovery/setup/reference recording. Real original logins,
  exact ledger/event assertions, direct permission/constraint denials and isolated CLI.
- [x] `services/access/deployment/package_runtime.py`, Dockerfile/context/tests -- root
  owns offline production-only frozen packaging and hardened image proof with source/
  lock provenance. No migration credentials/startup DDL or PtS installation dependency.
- [x] Access runbook and Leave evidence/tracker -- acceptance mapping, approved manual
  cohort adoption, release/recovery and five impact decisions; historical evidence retained.

Acceptance:
- Given exact authorized platform command, when assigning registered account capability,
  then verified account/actor observation precedes local locks, scope FK rejects organization
  capabilities, absence/revision/grant identity is checked, and one intended change commits
  atomically. Disabled apps may be configured without claiming effective admission.
- Given retries, concurrent commands, stale state or required evidence failure, when
  executing/recovering, then one outcome/event exists for a changed operation, unchanged
  has no fictitious event, changed input conflicts, and rollback leaves no partial grant.
- Given inactive account or revoked/regranted record, when revoking/retrying, then exact
  retained grant/revision controls removal; revoke needs no live account observation and
  delayed revoke cannot affect a newer regrant. No other account/person grants are unioned.
- Given absent/foreign authority or runtime credential/context spoof, when writing or
  looking up receipts, then deny before projection/evidence disclosure; runtime cannot
  DDL/write and account-scoped reads do not expose another account on reused connection.
- Given delivered organization registration/configuration/grant commands, when verifying
  current clean/previous16 upgrades and native organization transitions, then preserve
  their IDs, attribution, receipts, semantics and independent scope. Test both directions
  of scope mismatch and no cross-scope implied grants; ACCESS-B owns effective decisions.
- Given retained read-only synthetic legacy11 PtS rows, when preparing explicitly selected
  cohort account commands, then verify known permission/actor mappings and preserve old
  composite IDs/creator strings; unknown/missing mappings block preparation. New grants
  use actual executor, not guessed legacy actor. No automatic conversion or raw-schema
  takeover; incompatible legacy source remains unchanged at11. Planned consumer cutover
  and corpus migration stay gated on ACCESS-B/PTS-ADOPT.
- Given controlled migration/build failure, when reconciling, then activation stays blocked,
  previous state/data or exact rollback is proved, forward retry is explicit, and prior
  owner clients remain compatible. Actual locked production image starts nonroot read-only
  without setup credentials; type/source tests alone do not prove native permissions.

## Implementation Notes

No unresolved product choice. Native-only scratch mutations/builds are reversible and
already authorized; preserve frames. Private baseline: .local/leave-access-a-20261026/.
Root alone owns fixtures, stack lifecycle, independent reference publication and image
proof. Credit existing native records separately from fresh current-head proof. Capture
source/tool/log hashes and failed attempts. No UI/context/ADR change; document scaffold
reuse and owner-local deviations. User authorized autonomous routine implementation.

## Spec Change Log

## Review Triage Log

## Verification

Prepared Python: platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python.
Run smallest acceptance failure first, then affected owner/release suite with
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, -I -B -m pytest, -p no:cacheprovider. Both composers,
owned --no-seeds, must pass. Native only existing Leave run88a737dd-ad7b-429a-a83c-5d103716d659,
DB55582/Auth55581, explicitly bound scratch DB/credentials and actual container/network
check. Reuse synthetic actors/Auth inputs; never reset earlier frames or rotate credentials.

Verification complete before independent review: 2,021 owner/release tests;12 native stages;
7 supplemental native stages; five final owner catalog pairs; controlled clean/previous/
failure-forward-retry; previous26 client operations; explicit legacy11 cohort; locked image.
Both composers, OpenAPI and bundle checks pass. See
[Access evidence](../../apps/leave/docs/testing/e1-access-configuration-evidence.md).
Dirty pre-existing work is pinned by the pre-edit278-file byte capture in addition to the
canonical HEAD above; the task review diff excludes unchanged earlier deliveries/caches.



Review content: the unified diff at `
--- /dev/null
+++ b/services/access/.gitignore
@@ -0,0 +1,3 @@
+# Owner production package and retained failed work; never source or credentials.
+runtime-bundle/
+.production-access-*/
--- /dev/null
+++ b/services/access/ACCOUNT-GRANTS.md
@@ -0,0 +1,74 @@
+# Controlled account capability grants
+
+`account_grant.assign` and `account_grant.revoke` configure an explicitly registered
+account capability through the existing isolated operator transport. Organization grants
+remain independent. Restricted runtime reads use forced RLS on the asserted current
+account; writes and operator evidence remain unavailable to runtime credentials. Configuring a disabled application does not confer effective
+admission; runtime enforcement and consumer cutover remain ACCESS-B work.
+
+The closed version1 envelope uses platform scope. Assignment creation supplies
+`account_id`, `permission`, and `expected_absent: true`. Updating an existing retained
+grant supplies the exact UUID `grant_id` and positive decimal string
+`expected_revision` instead of `expected_absent`. Revocation requires those same four
+exact target/revision fields. Actor, organization, membership, person and employment
+fields are forbidden. Server attribution comes from the original database login's
+current exact command, application and selected-account authority.
+
+Assign verifies the selected live Auth/profile and permanent account-kind actor through
+Identity's private `account_grant_target(uuid)` before local locks. The bounded observation
+expires after five seconds and is checked at deferred commit. The setup context contains
+no user account or organization. Revocation deliberately requires no live account
+observation: retained grant identity and revision protect removal after deactivation.
+Regrant retains the UUID and advances revision; a delayed older revoke cannot affect it.
+
+Each changed operation records one compact receipt and business event atomically with
+the grant. Unchanged operations have no event. Retry the exact command and operation ID
+following uncertain completion, or query the matching command/account/permission receipt
+under current original-login authority. Revocation receipt selection also requires the
+exact grant UUID. Changed input conflicts. Never create another operation merely to
+conceal an unresolved result.
+
+## Controlled release and recovery
+
+Coordinate Identity24 before Access17 under the existing controlled migration runner.
+Both append to delivered owner histories; neither runs at API or worker startup. Migration
+failure blocks activation. Inspect actual ledgers and retained data before explicitly
+retrying forward; do not automatically downgrade. Previous organization commands and
+Studies enrollment retain their prior independent behavior. Private native fixtures,
+failed-attempt journals, source/lock hashes, rollback-only reference rehearsal, previous
+client compatibility and the hardened image proof belong in the consuming Leave evidence.
+The catalog helpers fail closed until independently rehearsed references are published.
+
+The prepared offline owner interpreter is
+`platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`.
+Run tests with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `-I -B -m pytest`, and
+`-p no:cacheprovider`. `tests/test_account_grants.py` maps the closed command, exact
+receipt, selector, context and observation contracts. `tests/qualify_account_grants.py`
+consumes an explicit private root-prepared Leave fixture, checks the actual retained
+run/container/network binding, uses real original logins and the isolated CLI, and
+records exclusive append-only attempt evidence. It never bootstraps or discovers
+accounts, roles, authority or catalog references. Unit tests do not establish database
+permissions or migration rollback.
+
+## Explicit legacy cohort preparation
+
+Keep synthetic legacy11 PtS rows read-only, including composite grant IDs and historical
+creator strings. Select a reviewed cohort manually. Validate each known permission maps
+to a registered account-scoped capability and each selected account has the verified
+permanent account actor mapping. Unknown capabilities or missing/ambiguous mappings block
+preparation. Generate ordinary explicit account assignment commands with actual executor
+attribution; do not reuse a legacy creator as the new executor. Preserve the old source
+at11 when incompatible. Do not union old organization grants, invent employment or
+membership, convert automatically, or take over raw legacy tables. PtS consumer cutover
+and corpus storage migration remain gated on ACCESS-B and PTS-ADOPT.
+
+## Impact decisions
+
+- Scaffold: reuse the proven controlled owner migration, isolated operator, and offline
+  production packaging patterns. Access owns its SQL, account contracts and local
+  packaging adaptation; no unproven generic import/authorization framework is added.
+- Shared UI: no UI surface or reusable UI change is required.
+- Agent context: existing account/organization ownership and attribution rules suffice.
+- Documentation: this owner runbook and Leave release/acceptance evidence track the change.
+- ADR: accepted account-scope, attribution and release decisions are implemented; no new
+  decision or amendment is required.
--- a/services/access/access_operator.py
+++ b/services/access/access_operator.py
@@ -9,7 +9,7 @@
 import rfc8785
 from sqlalchemy import text
 from identity_operator import OperatorError
-from access_operator_input import parse_command, RegisterApplicationCommand, RegisterPermissionCommand, RegisterEntryPermissionCommand, SetApplicationEnabledCommand, ConfigureOrganizationApplicationCommand, AssignGrantCommand, RevokeGrantCommand
+from access_operator_input import parse_command, AssignAccountGrantCommand, RevokeAccountGrantCommand, RegisterApplicationCommand, RegisterPermissionCommand, RegisterEntryPermissionCommand, SetApplicationEnabledCommand, ConfigureOrganizationApplicationCommand, AssignGrantCommand, RevokeGrantCommand
 
 @dataclass(frozen=True)
 class ApplicationTarget:
@@ -67,6 +67,21 @@
     disposition: Literal['changed', 'unchanged']
     revision: str
     event_id: str | None
+
+@dataclass(frozen=True)
+class AccountGrantTarget:
+    grant_id: str
+    account_id: str
+    permission: str
+
+@dataclass(frozen=True)
+class AccountGrantResult:
+    command: Literal['account_grant.assign','account_grant.revoke']
+    target: AccountGrantTarget
+    disposition: Literal['created','changed','unchanged']
+    revision: str
+    event_id: str | None
+
 
 @dataclass(frozen=True)
 class PermissionTarget:
@@ -109,7 +124,7 @@
 @dataclass(frozen=True)
 class Receipt:
     operation_id: str
-    result: RevokeGrantResult | AssignGrantResult | ConfigureOrganizationApplicationResult | SetApplicationEnabledResult | RegisterApplicationResult | RegisterPermissionResult | RegisterEntryPermissionResult
+    result: AccountGrantResult | RevokeGrantResult | AssignGrantResult | ConfigureOrganizationApplicationResult | SetApplicationEnabledResult | RegisterApplicationResult | RegisterPermissionResult | RegisterEntryPermissionResult
     command_version: int
     result_version: int
     committed_at: datetime
@@ -121,8 +136,10 @@
     value['operation_id'] = str(UUID(value['operation_id']))
     if value['scope']['kind'] == 'organization':
         value['scope']['org_id'] = str(UUID(value['scope']['org_id']))
-    if isinstance(command, (AssignGrantCommand, RevokeGrantCommand)):
+    if isinstance(command, (AssignGrantCommand, RevokeGrantCommand, AssignAccountGrantCommand, RevokeAccountGrantCommand)):
         value['payload']['account_id'] = str(UUID(value['payload']['account_id']))
+    if isinstance(command,(AssignAccountGrantCommand,RevokeAccountGrantCommand)) and 'grant_id' in value['payload']:
+        value['payload']['grant_id'] = str(UUID(value['payload']['grant_id']))
     return rfc8785.dumps(value)
 
 
@@ -169,6 +186,23 @@
 def _receipt(row, operation_id, command='application.register'):
     if row is None:
         return None
+    if command in ('account_grant.assign','account_grant.revoke'):
+        try:
+            result, cv, rv, instant = row
+            target = result['target']
+            valid = (type(cv) is int and cv == 1 and type(rv) is int and rv == 1
+                and type(result) is dict and set(result)=={'target','disposition','revision','event_id'}
+                and type(target) is dict and set(target)=={'grant_id','account_id','permission'}
+                and _canonical_uuid(target['grant_id']) and _canonical_uuid(target['account_id'])
+                and valid_permission(target['permission']) and _positive_decimal(result['revision'])
+                and isinstance(instant,datetime) and instant.tzinfo is not None)
+            disposition,event,revision=result['disposition'],result['event_id'],result['revision']
+            valid = valid and ((command=='account_grant.assign' and disposition=='created' and revision=='1' and _canonical_uuid(event))
+                or (disposition=='changed' and int(revision)>1 and _canonical_uuid(event))
+                or (disposition=='unchanged' and event is None))
+        except (ValueError,TypeError,AttributeError,KeyError):valid=False
+        if not valid:raise OperatorError('operation_verification_unavailable',operation_id)
+        return Receipt(operation_id,AccountGrantResult(command,AccountGrantTarget(**target),disposition,revision,event),1,1,instant)
     if command in ('grant.assign','grant.revoke'):
         return _grant_receipt(row,operation_id,command)
     valid = False
@@ -266,6 +300,12 @@
     deadline = time.monotonic() + 10
     command = parse_command(body)
     operation_id = str(UUID(command.operation_id))
+    if isinstance(command,(AssignAccountGrantCommand,RevokeAccountGrantCommand)):
+        return _run(connection,operation_id,
+            'SELECT * FROM access.change_account_grant(CAST(:operation AS uuid),:command,CAST(:account AS uuid),:permission,CAST(:grant AS uuid),:absent,:revision,:reason,:evidence,:canonical)',
+            dict(operation=operation_id,command=command.command,account=str(UUID(command.payload.account_id)),permission=command.payload.permission,
+                grant=getattr(command.payload,'grant_id',None),absent=getattr(command.payload,'expected_absent',False),revision=getattr(command.payload,'expected_revision',None),
+                reason=command.reason_code,evidence=command.evidence_ref,canonical=canonical_command(command)),deadline,command.command)
     if isinstance(command,RevokeGrantCommand):
         return _run(connection,operation_id,
             'SELECT * FROM access.revoke_organization_grant(CAST(:operation AS uuid),CAST(:org AS uuid),:grant,CAST(:account AS uuid),CAST(:member AS bigint),:permission,:revision,:reason,:evidence,:canonical)',
@@ -309,6 +349,16 @@
 
 
 def outcome(connection, operation_id, *, command='application.register', app_id=None, permission=None, org_id=None, account_id=None, membership_id=None, grant_id=None):
+    if command in ('account_grant.assign','account_grant.revoke'):
+        try:
+            valid=(app_id is None and org_id is None and membership_id is None and _canonical_uuid(operation_id)
+                and _canonical_uuid(account_id) and valid_permission(permission)
+                and (grant_id is None if command=='account_grant.assign' else _canonical_uuid(grant_id)))
+        except (ValueError,TypeError,AttributeError):valid=False
+        if not valid:raise OperatorError('command_invalid')
+        return _run(connection,operation_id,
+            'SELECT * FROM access.account_grant_outcome(CAST(:operation AS uuid),:command,CAST(:account AS uuid),:permission,CAST(:grant AS uuid))',
+            dict(operation=operation_id,command=command,account=account_id,permission=permission,grant=grant_id),time.monotonic()+10,command)
     if command in ('grant.assign','grant.revoke'):
         valid = False
         try:
--- a/services/access/access_operator_input.py
+++ b/services/access/access_operator_input.py
@@ -135,7 +135,33 @@
     command: Literal['grant.revoke'] = field(default='grant.revoke', init=False)
 
 
-Command = RegisterApplicationCommand | RegisterPermissionCommand | RegisterEntryPermissionCommand | SetApplicationEnabledCommand | ConfigureOrganizationApplicationCommand | AssignGrantCommand | RevokeGrantCommand
+@dataclass(frozen=True, repr=False)
+class CreateAccountGrantPayload:
+    account_id: str
+    permission: str
+    expected_absent: Literal[True]
+
+@dataclass(frozen=True, repr=False)
+class ExistingAccountGrantPayload:
+    account_id: str
+    permission: str
+    grant_id: str
+    expected_revision: str
+
+@dataclass(frozen=True, repr=False)
+class AssignAccountGrantCommand(_Envelope):
+    scope: PlatformScope
+    payload: CreateAccountGrantPayload | ExistingAccountGrantPayload
+    command: Literal['account_grant.assign'] = field(default='account_grant.assign', init=False)
+
+@dataclass(frozen=True, repr=False)
+class RevokeAccountGrantCommand(_Envelope):
+    scope: PlatformScope
+    payload: ExistingAccountGrantPayload
+    command: Literal['account_grant.revoke'] = field(default='account_grant.revoke', init=False)
+
+
+Command = AssignAccountGrantCommand | RevokeAccountGrantCommand | RegisterApplicationCommand | RegisterPermissionCommand | RegisterEntryPermissionCommand | SetApplicationEnabledCommand | ConfigureOrganizationApplicationCommand | AssignGrantCommand | RevokeGrantCommand
 _APP_ID = re.compile(r'[a-z][a-z0-9_]{1,63}')
 
 
@@ -150,7 +176,21 @@
         _require(type(evidence) is str and _EVIDENCE.fullmatch(evidence) is not None and '://' not in evidence)
     common = dict(schema_version=1, operation_id=operation_id, reason_code=reason, evidence_ref=evidence)
     name = doc['command']
-    _require(type(name) is str and name in ('application.register', 'permission.register', 'entry_permission.register', 'application.set_enabled', 'organization_application.configure', 'grant.assign', 'grant.revoke'))
+    _require(type(name) is str and name in ('application.register', 'permission.register', 'entry_permission.register', 'application.set_enabled', 'organization_application.configure', 'grant.assign', 'grant.revoke', 'account_grant.assign', 'account_grant.revoke'))
+    if name in ('account_grant.assign','account_grant.revoke'):
+        scope = _object(doc['scope'], {'kind'})
+        _require(scope['kind'] == 'platform')
+        payload = _object(doc['payload'], {'account_id','permission'}, {'expected_absent','grant_id','expected_revision'})
+        account = _uuid(payload['account_id'])
+        permission = payload['permission']
+        _require(type(permission) is str and permission.isascii() and 1 <= len(permission) <= 200 and '\x00' not in permission)
+        if name == 'account_grant.assign' and set(payload) == {'account_id','permission','expected_absent'}:
+            _require(payload['expected_absent'] is True)
+            typed = CreateAccountGrantPayload(account,permission,True)
+        else:
+            _require(set(payload) == {'account_id','permission','grant_id','expected_revision'})
+            typed = ExistingAccountGrantPayload(account,permission,_uuid(payload['grant_id']),_decimal(payload['expected_revision']))
+        return (AssignAccountGrantCommand if name == 'account_grant.assign' else RevokeAccountGrantCommand)(**common,scope=PlatformScope(),payload=typed)
     if name == 'grant.revoke':
         scope = _object(doc['scope'], {'kind', 'org_id'})
         _require(scope['kind'] == 'organization')
--- a/services/access/deployment/Dockerfile
+++ b/services/access/deployment/Dockerfile
@@ -1,10 +1,15 @@
-FROM python:3.12-slim-bookworm
-ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
-WORKDIR /app
-COPY apps/pts/requirements.txt /tmp/requirements.txt
-RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd --uid 10001 --create-home api
-COPY services/access/*.py services/access/
-USER 10001:10001
+# The pinned carrier supplies OS libraries; Access runs the selected frozen Python3.15 bundle.
+FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e AS verified
+ENV PYTHONDONTWRITEBYTECODE=1
+COPY services/access /binding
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
-CMD ["uvicorn", "main:app", "--app-dir", "services/access", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "critical", "--timeout-graceful-shutdown", "20"]
+HEALTHCHECK --interval=5s --timeout=2s --start-period=10s --retries=4 CMD ["/opt/python/bin/python3.15", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=1)"]
+CMD ["/opt/python/bin/python3.15", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "critical", "--timeout-graceful-shutdown", "20"]
--- a/services/access/deployment/Dockerfile.dockerignore
+++ b/services/access/deployment/Dockerfile.dockerignore
@@ -1,9 +1,18 @@
 **
-!apps/pts/requirements.txt
-!services/access/*.py
-**/.env*
-**/__pycache__/**
-**/.pytest_cache/**
-**/tests/**
-**/*.pyc
-**/.local/**
+!services/
+!services/access/
+!services/access/runtime-bundle/
+!services/access/runtime-bundle/**
+!services/access/deployment/
+!services/access/deployment/Dockerfile
+!services/access/deployment/Dockerfile.dockerignore
+!services/access/deployment/package_runtime.py
+!services/access/deployment/verify_runtime.py
+!services/access/pyproject.toml
+!services/access/uv.lock
+!services/access/main.py
+!services/access/organization_check.py
+!services/access/studies_access.py
+!services/access/studies_identity.py
+!services/access/studies_contract.py
+!services/access/identity_preferences.py
--- /dev/null
+++ b/services/access/deployment/package_runtime.py
@@ -0,0 +1,51 @@
+"""Explicit offline Access production packaging from this owner's frozen lock."""
+import argparse
+import json
+import os
+from pathlib import Path
+import shutil
+import subprocess
+import sys
+import tempfile
+sys.path.insert(0,str(Path(__file__).resolve().parent))
+from verify_runtime import INPUTS,SOURCES,digest,inventory,verify
+
+def package(root,python,uv,cache,output):
+    root=root.resolve();output=output.absolute()
+    if output.exists() or output.is_symlink():raise ValueError('access_package_output_exists')
+    if not all(p.is_absolute() and p.exists() for p in (python,uv,cache)) or output.parent.is_symlink():raise ValueError('access_package_inputs_invalid')
+    if not python.is_file() or not uv.is_file() or not cache.is_dir():raise ValueError('access_package_inputs_invalid')
+    before={name:digest(root/name) for name in INPUTS}
+    clean={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8','UV_CACHE_DIR':str(cache),'UV_PYTHON_DOWNLOADS':'never','UV_OFFLINE':'1','PYTHONDONTWRITEBYTECODE':'1'}
+    def run(argv,environment=clean):
+        result=subprocess.run([str(x) for x in argv],cwd=root,env=environment,capture_output=True,text=True,timeout=180)
+        if result.returncode:raise ValueError('access_package_tool_failed')
+        return result.stdout.strip()
+    selected=json.loads(run([python,'-I','-B','-c','import json,sys,platform;print(json.dumps({"version":platform.python_version(),"prefix":sys.base_prefix}))']))
+    if selected['version']!='3.15.0' or run([uv,'--version']).split()[:2]!=['uv','0.13.1']:raise ValueError('access_package_tool_version_invalid')
+    output.parent.mkdir(parents=True,exist_ok=True)
+    # Failed work is retained; output is published only after complete verification.
+    work=Path(tempfile.mkdtemp(prefix='.production-access-',dir=output.parent))
+    environment=work/'environment';candidate=work/'runtime-bundle';candidate.mkdir()
+    env={**clean,'UV_PROJECT_ENVIRONMENT':str(environment)}
+    run([uv,'sync','--frozen','--no-dev','--offline','--python',python,'--project',root],env)
+    site=environment/'lib/python3.15/site-packages'
+    if not site.is_dir():raise ValueError('access_package_environment_invalid')
+    shutil.copytree(Path(selected['prefix']),candidate/'python',symlinks=True,ignore=shutil.ignore_patterns('site-packages','dist-packages','__pycache__','*.pyc'))
+    shutil.copytree(site,candidate/'site-packages',symlinks=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
+    code=candidate/'owner-code';code.mkdir()
+    for name in SOURCES:shutil.copy2(root/name,code/name)
+    if before!={name:digest(root/name) for name in INPUTS}:raise ValueError('access_package_source_changed')
+    manifest={'schema_version':1,'python_version':'3.15.0','uv_version':'0.13.1','inputs':before,'files':inventory(candidate)}
+    (candidate/'provenance.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
+    verify(root,candidate)
+    os.rename(candidate,output)
+    return manifest
+
+def main():
+    parser=argparse.ArgumentParser();parser.add_argument('--python',type=Path,required=True);parser.add_argument('--uv',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
+    try:package(Path(__file__).resolve().parents[1],args.python,args.uv,args.cache,args.output)
+    except Exception:raise SystemExit('access_runtime_packaging_failed') from None
+    print('access_runtime_packaged')
+
+if __name__=='__main__':main()
--- /dev/null
+++ b/services/access/deployment/verify_runtime.py
@@ -0,0 +1,36 @@
+"""Access build-only frozen runtime custody; no credentials or startup migrations."""
+import argparse
+import hashlib
+import json
+import os
+from pathlib import Path
+
+SOURCES=('main.py','organization_check.py','studies_access.py','studies_identity.py','studies_contract.py','identity_preferences.py')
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
+                if not path.resolve(strict=True).is_relative_to(root):raise ValueError('access_bundle_link_invalid')
+                result[relative]={'link':os.readlink(path)}
+            elif path.is_file():result[relative]={'sha256':digest(path)}
+            elif not path.is_dir():raise ValueError('access_bundle_file_invalid')
+    return result
+
+def verify(root,bundle):
+    manifest=json.loads((bundle/'provenance.json').read_text())
+    if set(manifest)!={'schema_version','python_version','uv_version','inputs','files'} or manifest['schema_version']!=1 or manifest['python_version']!='3.15.0' or manifest['uv_version']!='0.13.1':raise ValueError('access_bundle_invalid')
+    if manifest['inputs']!={name:digest(root/name) for name in INPUTS} or manifest['files']!=inventory(bundle):raise ValueError('access_bundle_stale')
+    return manifest
+
+if __name__=='__main__':
+    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--bundle',type=Path,required=True);args=parser.parse_args()
+    try:verify(args.root,args.bundle)
+    except Exception:raise SystemExit('access_runtime_verification_failed') from None
+    print('access_runtime_verified')
--- /dev/null
+++ b/services/access/identity-migrations/account-grant-target-reference.json
@@ -0,0 +1,378 @@
+{
+  "catalog": {
+    "access_command_owner_target_dependencies": {
+      "rows": 4,
+      "sha256": "c60b0997d609b8db3bbf656471c0519d9f25232b36d576ce2d93766be7df8474"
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
+      "rows": 24,
+      "sha256": "d4b9f3ba489ea4a7be9b01d8d9334ed38f6ef5150809d62fe5415e55dc0924ba"
+    },
+    "account_verification_effective_columns": {
+      "rows": 700,
+      "sha256": "4a9bb09e5d31f5088792c34b3f2b9b5ed89b9d14721a598ce68a05e9ab7a6a3d"
+    },
+    "account_verification_effective_functions": {
+      "rows": 60,
+      "sha256": "067ddf2aaa7984a948ed2a48f883869faa0d5e07b4e7c7a868357d3cd7eb6cd8"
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
+      "rows": 120,
+      "sha256": "1461f0684fa5b0a8f2c48d72174e8584262cef560bd08b22382fb4d856ea138d"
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
+      "rows": 60,
+      "sha256": "38bba32f9672434a4c4ebe8f8bbd4af5764c08d483efba12bab94f8116cb30bc"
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
+      "sha256": "7485b3180a5f6b8173dbfd8582c0c17a52c0c7f1b9ebad97445ecee89b195980"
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
+      "rows": 60,
+      "sha256": "c018c4b4f48342a6a476c1f53d88a0c216bac99251a1d46f14da1da4641a9a09"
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
+      "rows": 154,
+      "sha256": "d61aa3cfad83784f16c56f244092085899cc1105255efa04b11c6b7b018fbcf4"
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
+      "rows": 360,
+      "sha256": "95af6ff94210210d5d47f5ecce22e5cf88d4cec11350f8b7561886e05f899d80"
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
+      "rows": 60,
+      "sha256": "4656cdc1667bed7db596fea586e5036e8884b029b0da281e55a5a78ac33d96db"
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
+      "rows": 61,
+      "sha256": "46516ce608e12aa7da3458faa7a465e205c1a9b6dfa7f73ae2e1f7dbd8543f2d"
+    },
+    "preferences_effective_columns": {
+      "rows": 704,
+      "sha256": "ac3fa05364b5b64e775873d7ad62591382b5486df73ac57b870f990f76d02678"
+    },
+    "preferences_effective_functions": {
+      "rows": 60,
+      "sha256": "3571ddf93933849471486976c0f7aa48ca7a9561624e369a91c6a93e640128d1"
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
+      "rows": 60,
+      "sha256": "a5e943dd81a9cc67f19ead427563d341a70500ed06d36127f426f095aafaf777"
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
+      "rows": 240,
+      "sha256": "7a6e96940d85e313c13982d9dbb3b371c5818648db11c10ded06cc278fd474c4"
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
+  "migration_sha256": "5de73be1544b581719e743f9bd09ffb96c0f17e78d8e11a1fdd1ebaaa8d98243",
+  "predecessor_reference_sha256": "93b3f573e4df2c92d6c936674e552bdadd8d6b2f68e22a3134c7ceaf9400683f"
+}
--- /dev/null
+++ b/services/access/identity-migrations/identity_account_grant_catalog.py
@@ -0,0 +1,42 @@
+"""Independent root-rehearsed selected-account projection catalog."""
+from hashlib import sha256
+import json
+from pathlib import Path
+from identity_preferences_catalog import snapshot
+HERE=Path(__file__).parent
+REFERENCE_SHA256='ec933c81061a5d4de659feac5961436a93a13650b6d22da727406e59ec3d6825'
+
+def reference_document(connection):
+    from identity_baseline import catalog_fingerprints
+    return dict(migration_sha256=sha256((HERE/'versions/0024_account_grant_target.py').read_bytes()).hexdigest(),
+        predecessor_reference_sha256=sha256((HERE/'language-preferences-reference.json').read_bytes()).hexdigest(),
+        catalog=catalog_fingerprints(snapshot(connection)))
+
+def verify_account_grant_catalog(connection):
+    from studies_migration_support import verify_roles
+    verify_roles(connection,'identity')
+    from identity_baseline import BaselineError,compare_catalog
+    trusted_predecessors()
+    path=HERE/'account-grant-target-reference.json'
+    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA256:raise BaselineError('identity_account_grant_reference_unavailable')
+    expected=json.loads(path.read_bytes());actual=reference_document(connection)
+    if any(expected.get(k)!=actual[k] for k in ('migration_sha256','predecessor_reference_sha256')):raise BaselineError('identity_account_grant_reference_unavailable')
+    compare_catalog(actual['catalog'],expected['catalog'])
+
+
+def trusted_predecessors():
+    from identity_baseline import BaselineError,trusted_check_reader_bridge_reference
+    from identity_preferences_catalog import REFERENCE_SHA256 as previous
+    trusted_check_reader_bridge_reference()
+    if sha256((HERE/'language-preferences-reference.json').read_bytes()).hexdigest()!=previous:raise BaselineError('identity_account_grant_reference_unavailable')
+    import identity_studies_catalog as studies
+    import identity_person_catalog as person
+    import identity_preferences_catalog as preferences
+    for filename,expected,migration in (
+        ('studies-setup-reference.json',studies.REFERENCE_SHA256,'0021_studies_account_setup.py'),
+        ('person-links-reference.json',person.REFERENCE_SHA256,'0022_person_links.py'),
+        ('language-preferences-reference.json',preferences.REFERENCE_SHA256,'0023_language_preferences.py')):
+        path=HERE/filename
+        if expected is None or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=expected:raise BaselineError('identity_account_grant_reference_unavailable')
+        reference=json.loads(path.read_bytes())
+        if reference.get('migration_sha256')!=sha256((HERE/'versions'/migration).read_bytes()).hexdigest():raise BaselineError('identity_account_grant_reference_unavailable')
--- a/services/access/identity-migrations/identity_baseline.py
+++ b/services/access/identity-migrations/identity_baseline.py
@@ -28,6 +28,7 @@
 STUDIES_SETUP_REVISION = 'identity_0021'
 PERSON_LINKS_REVISION = 'identity_0022'
 PREFERENCES_REVISION = 'identity_0023'
+ACCOUNT_GRANT_TARGET_REVISION = 'identity_0024'
 CHECK_READER_BRIDGE_REFERENCE_SHA256 = '154c165f0f5635d42f2ecca1a0b75033be0aa7ef344353042cbcfc3ed72770a7'
 CHECK_READER = 'access_check_reader'
 ORGANIZATION_TARGET_REFERENCE_SHA256 = 'ac95baf560fd71eef4fa4867e45cc79fb22072c16ebb1dce80185bf524730235'
@@ -223,6 +224,10 @@
 
 
 def verify_catalog(connection, kind):
+    if kind == 'account_grant_target':
+        from identity_account_grant_catalog import verify_account_grant_catalog
+        verify_account_grant_catalog(connection)
+        return
     if kind == 'language_preferences':
         from identity_preferences_catalog import verify_preferences_catalog
         verify_preferences_catalog(connection)
@@ -449,15 +454,15 @@
 
 def verify_owned_postcondition(connection, require_head=False):
     revision = verify_owned_history(connection)
-    if require_head and revision != PREFERENCES_REVISION:
+    if require_head and revision != ACCOUNT_GRANT_TARGET_REVISION:
         raise BaselineError('identity_unknown_history')
     verify_legacy_history(connection)
-    verify_catalog(connection, {REVISION: 'owned', ACTOR_REVISION: 'actor', PROJECTION_REVISION: 'projection', ORGANIZATION_REVISION: 'organization', AUTHORITY_REVISION: 'authority', COMMAND_REVISION: 'command', TARGET_REVISION: 'target', PROFILE_REVISION: 'profile', LEGACY_ROLES_REVISION: 'legacy_roles', TOKEN_HOOK_REVISION: 'token_hook', MEMBERSHIP_BINDING_REVISION: 'membership_binding', MEMBERSHIP_RETENTION_REVISION: 'membership_retention', MEMBERSHIP_RETIREMENT_REVISION: 'membership_retirement', ACTIVE_MEMBERSHIP_INDEX_REVISION: 'active_membership_index', MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION: 'membership_actor_attribution', MEMBERSHIP_RETIRE_COMMAND_REVISION: 'membership_retire_command', MEMBERSHIP_JOIN_COMMAND_REVISION: 'membership_join_command', ACCOUNT_ACTOR_ENSURE_REVISION: 'account_actor_ensure', ORGANIZATION_TARGET_REVISION: 'organization_target', CHECK_READER_BRIDGE_REVISION: 'check_reader_bridge', STUDIES_SETUP_REVISION:'studies_setup', PERSON_LINKS_REVISION:'person_links', PREFERENCES_REVISION:'language_preferences'}[revision])
+    verify_catalog(connection, {REVISION: 'owned', ACTOR_REVISION: 'actor', PROJECTION_REVISION: 'projection', ORGANIZATION_REVISION: 'organization', AUTHORITY_REVISION: 'authority', COMMAND_REVISION: 'command', TARGET_REVISION: 'target', PROFILE_REVISION: 'profile', LEGACY_ROLES_REVISION: 'legacy_roles', TOKEN_HOOK_REVISION: 'token_hook', MEMBERSHIP_BINDING_REVISION: 'membership_binding', MEMBERSHIP_RETENTION_REVISION: 'membership_retention', MEMBERSHIP_RETIREMENT_REVISION: 'membership_retirement', ACTIVE_MEMBERSHIP_INDEX_REVISION: 'active_membership_index', MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION: 'membership_actor_attribution', MEMBERSHIP_RETIRE_COMMAND_REVISION: 'membership_retire_command', MEMBERSHIP_JOIN_COMMAND_REVISION: 'membership_join_command', ACCOUNT_ACTOR_ENSURE_REVISION: 'account_actor_ensure', ORGANIZATION_TARGET_REVISION: 'organization_target', CHECK_READER_BRIDGE_REVISION: 'check_reader_bridge', STUDIES_SETUP_REVISION:'studies_setup', PERSON_LINKS_REVISION:'person_links', PREFERENCES_REVISION:'language_preferences', ACCOUNT_GRANT_TARGET_REVISION:'account_grant_target'}[revision])
 
 
 def verify_owned_history(connection):
     revisions = list(connection.execute(text('SELECT version_num FROM identity.alembic_version')).scalars())
-    if revisions not in ([REVISION], [ACTOR_REVISION], [PROJECTION_REVISION], [ORGANIZATION_REVISION], [AUTHORITY_REVISION], [COMMAND_REVISION], [TARGET_REVISION], [PROFILE_REVISION], [LEGACY_ROLES_REVISION], [TOKEN_HOOK_REVISION], [MEMBERSHIP_BINDING_REVISION], [MEMBERSHIP_RETENTION_REVISION], [MEMBERSHIP_RETIREMENT_REVISION], [ACTIVE_MEMBERSHIP_INDEX_REVISION], [MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION], [MEMBERSHIP_RETIRE_COMMAND_REVISION], [MEMBERSHIP_JOIN_COMMAND_REVISION], [ACCOUNT_ACTOR_ENSURE_REVISION], [ORGANIZATION_TARGET_REVISION], [CHECK_READER_BRIDGE_REVISION], [STUDIES_SETUP_REVISION], [PERSON_LINKS_REVISION], [PREFERENCES_REVISION]):
+    if revisions not in ([REVISION], [ACTOR_REVISION], [PROJECTION_REVISION], [ORGANIZATION_REVISION], [AUTHORITY_REVISION], [COMMAND_REVISION], [TARGET_REVISION], [PROFILE_REVISION], [LEGACY_ROLES_REVISION], [TOKEN_HOOK_REVISION], [MEMBERSHIP_BINDING_REVISION], [MEMBERSHIP_RETENTION_REVISION], [MEMBERSHIP_RETIREMENT_REVISION], [ACTIVE_MEMBERSHIP_INDEX_REVISION], [MEMBERSHIP_ACTOR_ATTRIBUTION_REVISION], [MEMBERSHIP_RETIRE_COMMAND_REVISION], [MEMBERSHIP_JOIN_COMMAND_REVISION], [ACCOUNT_ACTOR_ENSURE_REVISION], [ORGANIZATION_TARGET_REVISION], [CHECK_READER_BRIDGE_REVISION], [STUDIES_SETUP_REVISION], [PERSON_LINKS_REVISION], [PREFERENCES_REVISION], [ACCOUNT_GRANT_TARGET_REVISION]):
         raise BaselineError('identity_unknown_history')
     columns = connection.execute(text("SELECT column_name,data_type,character_maximum_length,is_nullable,column_default FROM information_schema.columns WHERE table_schema='identity' AND table_name='alembic_version' ORDER BY ordinal_position")).all()
     if [tuple(row) for row in columns] != [('version_num','character varying',32,'NO',None)]:
@@ -776,7 +781,8 @@
             grant_revoke_installed=bool(connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='revoke_organization_grant')")).scalar_one())
             reader_installed=bool(connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='check_organization_permission')")).scalar_one())
             studies_installed=bool(connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='enroll_studies_account')")).scalar_one())
-            access_catalog.verify_catalog(connection,'access_0016' if studies_installed else 'access_0015' if reader_installed else 'access_0014' if grant_revoke_installed else 'access_0013' if grant_assign_installed else 'access_0012' if grant_strict_installed else 'access_0011' if grant_bridge_installed else 'access_0010' if grant_storage_installed else 'access_0009' if configure_installed else 'access_0008' if storage_installed else 'access_0007' if enablement_installed else 'access_0006' if entry_installed else 'access_0005' if permission_installed else 'access_0004')
+            account_installed=bool(connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='change_account_grant')")).scalar_one())
+            access_catalog.verify_catalog(connection,'access_0017' if account_installed else 'access_0016' if studies_installed else 'access_0015' if reader_installed else 'access_0014' if grant_revoke_installed else 'access_0013' if grant_assign_installed else 'access_0012' if grant_strict_installed else 'access_0011' if grant_bridge_installed else 'access_0010' if grant_storage_installed else 'access_0009' if configure_installed else 'access_0008' if storage_installed else 'access_0007' if enablement_installed else 'access_0006' if entry_installed else 'access_0005' if permission_installed else 'access_0004')
             access_catalog.require_equal(access_catalog.rows(connection,"SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname='access'"),[('access_migrator',)])
             access_catalog.require_equal(access_catalog.acl(connection,"(SELECT oid FROM pg_namespace WHERE nspname='access')",'n'),
                 access_catalog.owner_acl(['USAGE','CREATE'])+ [('access_migrator',r,'USAGE',False) for r in ('access_runtime','access_operator','access_operator_authority_owner','access_command_owner')]+([('access_migrator','access_check_reader','USAGE',False)] if reader_installed else [])+([('access_migrator',r,'USAGE',False) for r in ('access_studies_owner','access_studies_runtime')] if studies_installed else []))
@@ -1173,7 +1179,8 @@
         # Installed state must validate every Access object/ACL, not just a routine.
         if installed:
             studies=connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='enroll_studies_account')")).scalar_one()
-            access_catalog.verify_catalog(connection,'access_0016' if studies else 'access_0015')
+            account_installed=bool(connection.execute(text("SELECT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access' AND p.proname='change_account_grant')")).scalar_one())
+            access_catalog.verify_catalog(connection,'access_0017' if account_installed else 'access_0016' if studies else 'access_0015')
         return installed
     except access_catalog.BaselineError:
         raise BaselineError('identity_check_reader_extension_unsafe') from None
--- /dev/null
+++ b/services/access/identity-migrations/versions/0024_account_grant_target.py
@@ -0,0 +1,51 @@
+"""Private selected-account observation for controlled Access configuration."""
+from alembic import op
+revision='identity_0024'
+down_revision='identity_0023'
+branch_labels=None
+depends_on=None
+SQL=r'''
+GRANT SELECT(account_id,actor_id,actor_kind) ON identity.account_actor TO identity_account_verification_owner;
+GRANT SELECT(id,kind,actor_key) ON identity.actor TO identity_account_verification_owner;
+CREATE POLICY account_grant_target_profile ON identity.users FOR SELECT TO identity_account_verification_owner
+ USING(current_setting('app.context_kind',true)='setup'
+ AND nullif(current_setting('app.account_id',true),'') IS NULL
+ AND nullif(current_setting('app.org_id',true),'') IS NULL
+ AND id::text=current_setting('app.target_account_id',true));
+CREATE FUNCTION identity.account_grant_target(p_account uuid)
+RETURNS TABLE(account_id uuid,actor_id uuid)
+LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+BEGIN
+ IF current_setting('app.context_kind',true) IS DISTINCT FROM 'setup'
+ OR nullif(current_setting('app.account_id',true),'') IS NOT NULL
+ OR nullif(current_setting('app.org_id',true),'') IS NOT NULL
+ OR current_setting('app.target_account_id',true) IS DISTINCT FROM p_account::text
+ OR p_account IS NULL OR p_account='00000000-0000-0000-0000-000000000000'
+ OR (current_setting('app.actor_id',true) ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
+ AND current_setting('app.actor_id',true)<>'00000000-0000-0000-0000-000000000000') IS NOT TRUE THEN RETURN; END IF;
+ RETURN QUERY SELECT u.id,m.actor_id FROM identity.users u
+ JOIN auth.users a ON a.id=u.id AND a.deleted_at IS NULL
+ JOIN identity.account_actor m ON m.account_id=u.id AND m.actor_kind='account'
+ JOIN identity.actor actor ON actor.id=m.actor_id AND actor.kind='account' AND actor.actor_key IS NULL
+ WHERE u.id=p_account AND u.deleted_at IS NULL AND u.is_system IS NOT TRUE AND u.actor_key IS NULL;
+END $f$;
+DO $acl$
+DECLARE r record;a record;grantee text;
+BEGIN
+ SELECT p.proowner owner,p.proacl acl,p.oid::regprocedure::text object INTO r FROM pg_proc p
+ WHERE p.oid='identity.account_grant_target(uuid)'::regprocedure;
+ EXECUTE format('REVOKE ALL ON FUNCTION %s FROM PUBLIC',r.object);
+ FOR a IN SELECT DISTINCT x.grantee FROM aclexplode(r.acl) x WHERE x.grantee<>r.owner LOOP
+ grantee:=CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(a.grantee)) END;
+ EXECUTE format('REVOKE ALL ON FUNCTION %s FROM %s',r.object,grantee); END LOOP;
+END $acl$;
+GRANT EXECUTE ON FUNCTION identity.account_grant_target(uuid) TO access_command_owner;
+GRANT CREATE ON SCHEMA identity TO identity_account_verification_owner;
+ALTER FUNCTION identity.account_grant_target(uuid) OWNER TO identity_account_verification_owner;
+REVOKE CREATE ON SCHEMA identity FROM identity_account_verification_owner;
+'''
+def upgrade():
+    from identity_baseline import verify_catalog
+    verify_catalog(op.get_bind(),'language_preferences')
+    op.get_bind().exec_driver_sql(SQL,execution_options={'no_parameters':True})
+def downgrade():raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
--- a/services/access/identity_operator_target.py
+++ b/services/access/identity_operator_target.py
@@ -50,7 +50,7 @@
 def _leave_binding(environment_target,run_id,owner,namespace):
     # Acceptance-only binding to a separately prepared owner credential. The
     # ordinary KDG manifest/secret workflow remains unchanged.
-    _require(owner=='identity' and run_id==LEAVE_RUN and type(namespace) is str
+    _require(owner in ('identity','access') and run_id==LEAVE_RUN and type(namespace) is str
         and re.fullmatch('[0-9a-f]{8}',namespace) is not None)
     source=_path(environment_target);_require(source==ROOT/LEAVE_ENV_REF)
     raw=dev.read(source);environment=dev.decode(raw);native_cli.validate_target(environment)
@@ -63,16 +63,16 @@
     _require(len(rows)==1 and rows[0]['State']['Running'] is True
         and rows[0]['NetworkSettings']['Ports']['5432/tcp']==[{'HostIp':'127.0.0.1','HostPort':'55582'}]
         and rows[0]['NetworkSettings']['Networks'][project+'-network']['NetworkID']==network)
-    secret_ref=str(Path(LEAVE_RUN_REF)/run_id/'secrets/identity-operator.env')
+    secret_ref=str(Path(LEAVE_RUN_REF)/run_id/('secrets/'+owner+'-operator.env'))
     with dev.directory(run/'secrets') as secrets:
-        dev.check_private(secrets);secret=dev.read_at(secrets,'identity-operator.env',protected=True)
-    _require(len(secret)<=1024 and re.fullmatch(rb'IDENTITY_OPERATOR_PASSWORD=[^\x00\r\n]+\n?',secret) is not None)
+        dev.check_private(secrets);secret=dev.read_at(secrets,owner+'-operator.env',protected=True)
+    _require(len(secret)<=1024 and re.fullmatch(owner.upper().encode()+rb'_OPERATOR_PASSWORD=[^\x00\r\n]+\n?',secret) is not None)
     password=secret.removesuffix(b'\n').split(b'=',1)[1].decode('utf-8',errors='strict')
     _require('$' not in password and '`' not in password and dev.read(source)==raw)
-    descriptor=dict(schema_version=1,owner_id='identity',environment_kind=environment['environment_kind'],
+    descriptor=dict(schema_version=1,owner_id=owner,environment_kind=environment['environment_kind'],
         run_id=run_id,environment_target_ref=LEAVE_ENV_REF,target_sha256=dev.digest(raw),
-        database='idb_88a737ddad7b_'+namespace,database_login='identity_operator',secret_ref=secret_ref,namespace=namespace)
-    return descriptor,Target(run/('identity-operator-'+namespace+'.json'),run_id,descriptor['database'],55582,password,'identity')
+        database=('idb_' if owner=='identity' else 'aca_')+'88a737ddad7b_'+namespace,database_login=owner+'_operator',secret_ref=secret_ref,namespace=namespace)
+    return descriptor,Target(run/(owner+'-operator-'+namespace+'.json'),run_id,descriptor['database'],55582,password,owner)
 
 
 def _binding(environment_target, run_id, owner='identity', namespace=None):
@@ -131,8 +131,8 @@
     try:
         path = _path(path)
         if path.parent.parent==ROOT/LEAVE_RUN_REF:
-            _require(owner=='identity')
-            match=re.fullmatch(r'identity-operator-([0-9a-f]{8})\.json',path.name)
+            _require(owner in ('identity','access'))
+            match=re.fullmatch(owner+r'-operator-([0-9a-f]{8})\.json',path.name)
             _require(match is not None)
             expected,target=_leave_binding(ROOT/LEAVE_ENV_REF,path.parent.name,owner,match.group(1))
             with dev.directory(path.parent) as run:
--- /dev/null
+++ b/services/access/migrations/access_account_grant_catalog.py
@@ -0,0 +1,58 @@
+"""Source-bound Access17 catalog; reference is independently published by root."""
+from hashlib import sha256
+import json
+from pathlib import Path
+from sqlalchemy import text
+HERE=Path(__file__).parent
+REFERENCE_SHA256='c860465c21de13db4ce383aa7b0732bd4846be5503e3449556c1c1fc0142b488'
+
+def snapshot(connection):
+    # Reuse existing selected catalog queries, restricted to this owner. This is
+    # evidence for this migration, not a generic runtime authorization framework.
+    queries={
+        'relations': "SELECT c.relname,c.relkind,pg_get_userbyid(c.relowner),c.relrowsecurity,c.relforcerowsecurity,coalesce(c.relacl::text,'') FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='access' AND c.relname NOT LIKE 'alembic_version%'",
+        'columns': "SELECT c.relname,a.attname,a.attnum,format_type(a.atttypid,a.atttypmod),a.attnotnull,coalesce(pg_get_expr(d.adbin,d.adrelid),''),coalesce(a.attacl::text,'') FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace LEFT JOIN pg_attrdef d ON d.adrelid=c.oid AND d.adnum=a.attnum WHERE n.nspname='access' AND c.relkind='r' AND c.relname<>'alembic_version' AND a.attnum>0 AND NOT a.attisdropped",
+        'constraints': "SELECT c.relname,k.conname,pg_get_constraintdef(k.oid,true),k.convalidated,k.condeferrable,k.condeferred FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='access' AND c.relname<>'alembic_version'",
+        'functions': "SELECT p.proname,pg_get_function_identity_arguments(p.oid),pg_get_userbyid(p.proowner),pg_get_functiondef(p.oid),coalesce(p.proacl::text,'') FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='access'",
+        'policies': "SELECT tablename,policyname,permissive,roles::text,cmd,qual,with_check FROM pg_policies WHERE schemaname='access'",
+        'triggers': "SELECT c.relname,t.tgname,pg_get_triggerdef(t.oid,true),t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='access' AND NOT t.tgisinternal",
+        'effective_tables': "SELECT r.rolname,c.relname,p,has_table_privilege(r.oid,c.oid,p) FROM pg_roles r CROSS JOIN pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER']) p WHERE n.nspname='access' AND c.relkind='r' AND c.relname<>'alembic_version' AND r.rolname IN ('access_runtime','access_operator','access_command_owner','access_operator_authority_owner','access_check_reader','access_studies_owner','access_studies_runtime')",
+    }
+    return {category: sorted([list(row) for row in connection.execute(text(query))],key=lambda row:json.dumps(row,sort_keys=True)) for category,query in queries.items()}
+
+def fingerprints(value):
+    return {category:dict(sha256=sha256(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest(),rows=len(rows)) for category,rows in value.items()}
+
+def reference_document(connection):
+    return dict(migration_sha256=sha256((HERE/'versions/0017_account_grants.py').read_bytes()).hexdigest(),
+        predecessor_sources={path.name:sha256(path.read_bytes()).hexdigest() for path in sorted((HERE/'versions').glob('*.py')) if path.name<'0017'},
+        catalog=fingerprints(snapshot(connection)))
+
+def verify_account_grant_catalog(connection):
+    from studies_migration_support import verify_roles
+    verify_roles(connection,'access')
+    verify_runtime_role(connection)
+    from access_organization_check_catalog import verify_reader_role
+    verify_reader_role(connection,installed=True)
+    from access_baseline import BaselineError,verify_operator_roles
+    verify_operator_roles(connection)
+    path=HERE/'account-grants-reference.json'
+    if REFERENCE_SHA256 is None or not path.is_file() or sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA256:raise BaselineError('access_account_grant_reference_unavailable')
+    expected=json.loads(path.read_bytes());actual=reference_document(connection)
+    if any(expected.get(k)!=actual[k] for k in ('migration_sha256','predecessor_sources')):raise BaselineError('access_account_grant_reference_unavailable')
+    if actual['catalog']!=expected.get('catalog'):raise BaselineError('access_catalog_mismatch')
+
+
+def verify_runtime_role(connection):
+    """A standalone cross-owner catalog check must also reject SET-only edges."""
+    from access_baseline import BaselineError
+    row=connection.execute(text("SELECT rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls FROM pg_roles WHERE rolname='access_runtime'")).one_or_none()
+    if row is None or tuple(row)!=(True,False,False,False,False,False):raise BaselineError('access_runtime_role_unsafe')
+    edges=[tuple(edge) for edge in connection.execute(text("SELECT pg_get_userbyid(roleid),pg_get_userbyid(member),pg_get_userbyid(grantor),admin_option,coalesce((to_jsonb(m)->>'inherit_option')::boolean,(SELECT rolinherit FROM pg_roles WHERE oid=m.member)),coalesce((to_jsonb(m)->>'set_option')::boolean,true) FROM pg_auth_members m WHERE member=(SELECT oid FROM pg_roles WHERE rolname='access_runtime') OR roleid=(SELECT oid FROM pg_roles WHERE rolname='access_runtime')")).all()]
+    # Preserve the independently observed native ADMIN-only bootstrap. It grants
+    # no SET/INHERIT path to runtime; every outgoing or additional edge is denied.
+    if edges not in ([],[('access_runtime','postgres','supabase_admin',True,False,False)]):raise BaselineError('access_runtime_role_unsafe')
+    if edges:
+        bootstrap=[tuple(role) for role in connection.execute(text("SELECT rolname,rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit FROM pg_roles WHERE rolname IN ('postgres','supabase_admin') ORDER BY rolname")).all()]
+        if bootstrap!=[('postgres',True,False,True,True,True,True,True),('supabase_admin',True,True,True,True,True,True,True)]:raise BaselineError('access_runtime_role_unsafe')
+    if connection.execute(text("SELECT has_database_privilege('access_runtime',current_database(),'CREATE')")).scalar_one():raise BaselineError('access_runtime_role_unsafe')
--- a/services/access/migrations/access_baseline.py
+++ b/services/access/migrations/access_baseline.py
@@ -27,7 +27,7 @@
 
 
 def validate_revision(revisions):
-    if revisions not in (['access_0001'], ['access_0002'], ['access_0003'], ['access_0004'], ['access_0005'], ['access_0006'], ['access_0007'], ['access_0008'], ['access_0009'], ['access_0010'], ['access_0011'], ['access_0012'], ['access_0013'], ['access_0014'], [HEAD], [STUDIES_HEAD]):
+    if revisions not in (['access_0001'], ['access_0002'], ['access_0003'], ['access_0004'], ['access_0005'], ['access_0006'], ['access_0007'], ['access_0008'], ['access_0009'], ['access_0010'], ['access_0011'], ['access_0012'], ['access_0013'], ['access_0014'], [HEAD], [STUDIES_HEAD], ['access_0017']):
         raise BaselineError('access_unknown_history')
     return revisions[0]
 
@@ -171,6 +171,10 @@
 
 
 def verify_catalog(connection, revision):
+    if revision == 'access_0017':
+        from access_account_grant_catalog import verify_account_grant_catalog
+        verify_account_grant_catalog(connection)
+        return
     studies = revision == STUDIES_HEAD
     if studies: revision=HEAD
     names = [] if revision is None else ['grants','grants_pkey','grants_org_id_user_id_permission_key','alembic_version','alembic_version_pkc']
@@ -355,6 +359,10 @@
 # Existing Identity/bootstrap routines remain separately owned. Only these exact
 # definitions/ACLs may confer foreign definer execution on a restricted Access role.
 _FOREIGN_FUNCTIONS = {
+ # Independently observed rollback-only Identity24 rehearsal, retaining23+16
+ # compatibility while the coordinated additive owner release is staged.
+ ('identity','account_grant_target','p_account uuid'):('identity_account_verification_owner',frozenset(('64cdb1e12e6f68238e5351358d899066d4495d0b987abfcdf940ef6ea9fa0d3b',)),
+  '{identity_account_verification_owner=X/identity_account_verification_owner,access_command_owner=X/identity_account_verification_owner}'),
  ('identity','organization_target','p_org uuid'):('identity_target_projection_owner',frozenset(('cfeb0eda750962feb7e914e388d8c566bb9ae5f0a492395b3e73a25cd14b65b0',)),
   '{identity_target_projection_owner=X/identity_target_projection_owner,access_command_owner=X/identity_target_projection_owner}'),
  ('public','get_user_roles',''):('identity_migrator',frozenset((
--- /dev/null
+++ b/services/access/migrations/account-grants-reference.json
@@ -0,0 +1,51 @@
+{
+  "catalog": {
+    "columns": {
+      "rows": 139,
+      "sha256": "58cb94c803c153d0fa78929f581e0cf20fed3db6f42d6c58fad31281b3fd6c04"
+    },
+    "constraints": {
+      "rows": 138,
+      "sha256": "e4719f7a5c8346c12bd792152d2713e3376c1ba4da3de457a174f4a93a465289"
+    },
+    "effective_tables": {
+      "rows": 686,
+      "sha256": "bd199fe0ddd9eaaca8daaab130b866e30d78b37c8769504f72e8e93df9656de7"
+    },
+    "functions": {
+      "rows": 50,
+      "sha256": "b4386f6c30100ba6804b29d2844a3fb1acf90c2ec11a9cd903191c8f5e1f1853"
+    },
+    "policies": {
+      "rows": 17,
+      "sha256": "4e6f1b6ea2f00b877a7dd55db4f4a355187e4be6fa5af86ef7bf73ce02b362a2"
+    },
+    "relations": {
+      "rows": 36,
+      "sha256": "26f7601d25b081eb5a19e10de76660f82a2af7cfe19f1d898ec089adcbbd73fc"
+    },
+    "triggers": {
+      "rows": 39,
+      "sha256": "9bad327bb348d5dd6cc1eaab59f21d2948b645cdf75848e30e5fab43fdca09ac"
+    }
+  },
+  "migration_sha256": "8fc1c55cc8e0ef8e2229c7c34fe4cdae3f4f2d503b6cd6490b65616d4e1f7679",
+  "predecessor_sources": {
+    "0001_initial.py": "438611104dcb30e8e04d729c0047003487f93e889fa66093aca14a77612e409b",
+    "0002_membership_binding.py": "781e6e0c80700ab35b2f819891288fedde5137175547eb045651d8ef6c9d222d",
+    "0003_registry_storage.py": "889eec9bf64fd92f121987916441f56185aa613b069030869a74a1fde3cd1ae2",
+    "0004_application_register.py": "14d6e70b8142936700eb96d5e44cc6580be8c2e9bb06a00db841b529bf824807",
+    "0005_permission_register.py": "0841c8f32e8b0ec5cc887788c679f2bf06ffd21dc2208c3c2579b0e6c4502b30",
+    "0006_entry_permission_register.py": "2afdc4af475f030be8ec29c1b86ee32fd6d8a8f65474aad522975cc62c8dc346",
+    "0007_application_set_enabled.py": "ae0d5d993be92146fe19af2e335ce25fc440ea8b10c3689281bfde19c3ba8839",
+    "0008_organization_application_storage.py": "f72b9c1f19fc4aa78475bcebdddb3f3a78fe7014c86e9af17f620541877a808a",
+    "0009_organization_application_configure.py": "dbfabebe629ebef3048adbf86fa6a59d4422de8d60d1a6c597492babef71ac80",
+    "0010_grant_lifecycle_storage.py": "4641eec984f7320f8c22a1c129201b61b929c1a502a79088fb37227cabf4e510",
+    "0011_grant_registry_bridge.py": "ebe79ed6af35252e61a351bce5bc718e5ae8487a6ddbb961a01b54c9d9307152",
+    "0012_strict_grant_integrity.py": "ec36e083ac2c02191086171dcecb8ecc63d2b748eedc120b67354ee161604354",
+    "0013_grant_assign.py": "5d489e545e58d8b2887ad139875b5453c1ab62f408ae1cddd16beaa0f561cef3",
+    "0014_grant_revoke.py": "8b080c399796598505c658e96c8e1a993089f7bd80c3ab4f7068c3dd86991206",
+    "0015_organization_check.py": "8665495b7ee7ccffa9f684ca3fb57891704738e71a33dd76d6bd520cf30633f3",
+    "0016_studies_account_enrollment.py": "d6c7af76e4ea129f6cd17fdd4f608241e368692d07b1a89eb119037a1ef40560"
+  }
+}
--- /dev/null
+++ b/services/access/migrations/versions/0017_account_grants.py
@@ -0,0 +1,277 @@
+"""Independent retained account capability grants; controlled setup only."""
+from alembic import op
+revision='access_0017'
+down_revision='access_0016'
+branch_labels=None
+depends_on=None
+SQL=r'''
+ALTER TABLE access.operator_authorities DROP CONSTRAINT operator_authorities_command_check;
+ALTER TABLE access.operator_authorities ADD CONSTRAINT operator_authorities_command_check CHECK(command IN ('application.register','permission.register','entry_permission.register','application.set_enabled','organization_application.configure','grant.assign','grant.revoke','account_grant.assign','account_grant.revoke'));
+ALTER TABLE access.operator_authorities DROP CONSTRAINT operator_authorities_target_account_id_check;
+ALTER TABLE access.operator_authorities ADD CONSTRAINT operator_authorities_target_account_id_check CHECK(target_account_id IS NULL OR (command IN ('grant.assign','grant.revoke','account_grant.assign','account_grant.revoke') AND target_account_id<>'00000000-0000-0000-0000-000000000000'::uuid));
+ALTER TABLE access.operation_outcome DROP CONSTRAINT operation_outcome_command_type_check;
+ALTER TABLE access.operation_outcome ADD CONSTRAINT operation_outcome_command_type_check CHECK(command_type IN ('application.register','permission.register','entry_permission.register','application.set_enabled','organization_application.configure','grant.assign','grant.revoke','account_grant.assign','account_grant.revoke'));
+ALTER TABLE access.business_event DROP CONSTRAINT business_event_event_type_check;
+ALTER TABLE access.business_event ADD CONSTRAINT business_event_event_type_check CHECK(event_type IN ('access.application_registered','access.permission_registered','access.entry_permission_registered','access.application_availability_changed','access.organization_application_changed','access.organization_grant_assigned','access.organization_grant_revoked','access.account_grant_assigned','access.account_grant_revoked'));
+CREATE TABLE access.account_grants(
+ id uuid PRIMARY KEY CHECK(id<>'00000000-0000-0000-0000-000000000000'),
+ account_id uuid NOT NULL CHECK(account_id<>'00000000-0000-0000-0000-000000000000'),
+ permission text NOT NULL,scope_kind text NOT NULL DEFAULT 'account' CHECK(scope_kind='account'),
+ revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),revoked_at timestamptz CHECK(revoked_at IS NULL OR isfinite(revoked_at)),
+ created_by uuid NOT NULL CHECK(created_by<>'00000000-0000-0000-0000-000000000000'),
+ updated_by uuid NOT NULL CHECK(updated_by<>'00000000-0000-0000-0000-000000000000'),
+ created_at timestamptz NOT NULL DEFAULT statement_timestamp() CHECK(isfinite(created_at)),updated_at timestamptz NOT NULL DEFAULT statement_timestamp() CHECK(isfinite(updated_at)),
+ UNIQUE(account_id,permission),FOREIGN KEY(permission,scope_kind) REFERENCES access.permissions(permission,scope_kind));
+ALTER TABLE access.account_grants ENABLE ROW LEVEL SECURITY;
+ALTER TABLE access.account_grants FORCE ROW LEVEL SECURITY;
+DO $table_acl$
+DECLARE a record;grantee text;
+BEGIN
+ FOR a IN SELECT DISTINCT x.grantee FROM pg_class c,LATERAL aclexplode(c.relacl) x
+ WHERE c.oid='access.account_grants'::regclass AND x.grantee<>c.relowner LOOP
+ grantee:=CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(a.grantee)) END;
+ EXECUTE format('REVOKE ALL ON access.account_grants FROM %s',grantee);
+ END LOOP;
+END $table_acl$;
+REVOKE ALL ON access.account_grants FROM PUBLIC;
+GRANT SELECT,INSERT,UPDATE ON access.account_grants TO access_command_owner;
+GRANT SELECT ON access.account_grants TO access_runtime;
+CREATE POLICY account_grant_runtime_read ON access.account_grants FOR SELECT TO access_runtime
+ USING(current_setting('app.context_kind',true)='user' AND account_id::text=current_setting('app.account_id',true));
+CREATE POLICY account_grant_inspection ON access.account_grants FOR SELECT TO access_migrator USING(true);
+CREATE POLICY account_grant_command ON access.account_grants TO access_command_owner
+ USING(current_setting('app.context_kind',true)='setup' AND account_id::text=current_setting('app.target_account_id',true)
+ AND nullif(current_setting('app.account_id',true),'') IS NULL AND nullif(current_setting('app.org_id',true),'') IS NULL)
+ WITH CHECK(current_setting('app.context_kind',true)='setup' AND account_id::text=current_setting('app.target_account_id',true)
+ AND nullif(current_setting('app.account_id',true),'') IS NULL AND nullif(current_setting('app.org_id',true),'') IS NULL);
+CREATE FUNCTION access.account_grant_authority(p_command text,p_app text,p_account uuid) RETURNS uuid
+LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+ SELECT p.executor_actor_id FROM access.operator_principals p JOIN access.operator_authorities a USING(database_login)
+ WHERE p.database_login=session_user AND p.enabled AND a.enabled AND a.command=p_command
+ AND p_command IN ('account_grant.assign','account_grant.revoke') AND a.scope_kind='platform' AND a.org_id IS NULL
+ AND (a.application_id IS NULL OR a.application_id=p_app) AND (a.target_account_id IS NULL OR a.target_account_id=p_account)
+ ORDER BY a.id LIMIT 1
+$f$;
+CREATE FUNCTION access.guard_account_grant() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid; app text;
+BEGIN
+ IF current_user<>'access_command_owner' OR TG_OP NOT IN ('INSERT','UPDATE') THEN
+ RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_command_owner_required'; END IF;
+ SELECT p.app_id INTO app FROM access.permissions p WHERE p.permission=NEW.permission AND p.scope_kind='account';
+ executor:=access.account_grant_authority(CASE WHEN NEW.revoked_at IS NULL THEN 'account_grant.assign' ELSE 'account_grant.revoke' END,app,NEW.account_id);
+ IF executor IS NULL OR app IS NULL OR current_setting('app.actor_id',true) IS DISTINCT FROM executor::text
+ OR current_setting('app.context_kind',true) IS DISTINCT FROM 'setup'
+ OR nullif(current_setting('app.account_id',true),'') IS NOT NULL OR nullif(current_setting('app.org_id',true),'') IS NOT NULL
+ OR current_setting('app.target_account_id',true) IS DISTINCT FROM NEW.account_id::text THEN
+ RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_command_owner_required'; END IF;
+ IF TG_OP='INSERT' THEN
+ IF NEW.revision<>1 OR NEW.revoked_at IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_account_grant_invalid'; END IF;
+ NEW.created_by:=executor;NEW.updated_by:=executor;NEW.created_at:=statement_timestamp();NEW.updated_at:=NEW.created_at;
+ ELSE
+ IF (to_jsonb(NEW)-'revoked_at') IS DISTINCT FROM (to_jsonb(OLD)-'revoked_at')
+ OR NEW.revoked_at IS NOT DISTINCT FROM OLD.revoked_at OR OLD.revision=9223372036854775807
+ OR (NEW.revoked_at IS NOT NULL AND OLD.revoked_at IS NOT NULL) THEN
+ RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_account_grant_invalid'; END IF;
+ NEW.revision:=OLD.revision+1;NEW.updated_by:=executor;NEW.updated_at:=statement_timestamp();
+ IF NEW.revoked_at IS NOT NULL THEN NEW.revoked_at:=NEW.updated_at; END IF;
+ END IF;RETURN NEW;
+END $f$;
+CREATE TRIGGER account_grant_guard BEFORE INSERT OR UPDATE OR DELETE ON access.account_grants FOR EACH ROW EXECUTE FUNCTION access.guard_account_grant();
+CREATE TRIGGER account_grant_retention BEFORE TRUNCATE ON access.account_grants FOR EACH STATEMENT EXECUTE FUNCTION access.guard_account_grant();
+GRANT CREATE ON SCHEMA access TO access_command_owner,access_operator_authority_owner;
+REVOKE ALL ON FUNCTION access.account_grant_authority(text,text,uuid) FROM PUBLIC;
+GRANT EXECUTE ON FUNCTION access.account_grant_authority(text,text,uuid) TO access_command_owner;
+ALTER FUNCTION access.account_grant_authority(text,text,uuid) OWNER TO access_operator_authority_owner;
+SET LOCAL ROLE access_command_owner;
+CREATE FUNCTION access.require_account_grant_change() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE previous jsonb;
+BEGIN
+ previous:=CASE WHEN TG_OP='INSERT' THEN NULL ELSE jsonb_build_object('revoked_at',OLD.revoked_at,'revision',OLD.revision::text) END;
+ IF NOT EXISTS(SELECT 1 FROM access.operation_outcome o JOIN access.business_event e ON e.outcome_id=o.id
+ WHERE o.command_type=CASE WHEN NEW.revoked_at IS NULL THEN 'account_grant.assign' ELSE 'account_grant.revoke' END
+ AND o.scope_kind='platform' AND o.scope_id IS NULL AND o.executor_actor_id=NEW.updated_by AND o.committed_at=NEW.updated_at
+ AND o.result=jsonb_build_object('target',jsonb_build_object('grant_id',NEW.id,'account_id',NEW.account_id,'permission',NEW.permission),
+ 'disposition',CASE WHEN TG_OP='INSERT' THEN 'created' ELSE 'changed' END,'revision',NEW.revision::text,'event_id',e.event_id)
+ AND e.event_type=CASE WHEN NEW.revoked_at IS NULL THEN 'access.account_grant_assigned' ELSE 'access.account_grant_revoked' END
+ AND e.transition=jsonb_build_object('before',previous,'after',jsonb_build_object('revoked_at',NEW.revoked_at,'revision',NEW.revision::text))) THEN
+ RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_required_account_grant_change_missing'; END IF;RETURN NULL;
+END $f$;
+CREATE FUNCTION access.change_account_grant(p_operation uuid,p_command text,p_account uuid,p_permission text,p_grant uuid,p_absent boolean,p_revision text,p_reason text,p_evidence text,p_canonical bytea)
+RETURNS TABLE(result jsonb,command_version integer,result_version integer,committed_at timestamptz)
+LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid;app text;saved access.operation_outcome;bound access.account_grants;observed_actor uuid;observed timestamptz;
+ payload jsonb;expected jsonb;doc jsonb;canonical text;lock_document text;disposition text;event uuid;previous jsonb;violated text;
+BEGIN
+ IF current_setting('transaction_isolation')<>'read committed' OR p_operation IS NULL OR p_operation='00000000-0000-0000-0000-000000000000'
+ OR p_command IS NULL OR p_command NOT IN ('account_grant.assign','account_grant.revoke')
+ OR p_account IS NULL OR p_account='00000000-0000-0000-0000-000000000000'
+ OR p_permission IS NULL OR octet_length(p_permission) NOT BETWEEN 1 AND 200 OR octet_length(p_permission)<>length(p_permission)
+ OR p_absent IS NULL OR (p_absent AND (p_command<>'account_grant.assign' OR p_grant IS NOT NULL OR p_revision IS NOT NULL))
+ OR (NOT p_absent AND (p_grant IS NULL OR p_grant='00000000-0000-0000-0000-000000000000' OR p_revision IS NULL
+ OR p_revision COLLATE "C" !~ '^[1-9][0-9]{0,18}$' OR (length(p_revision)=19 AND p_revision COLLATE "C">'9223372036854775807')))
+ OR p_reason IS NULL OR p_reason NOT IN ('initial_setup','synthetic_fixture','identity_adoption','access_change','setup_correction')
+ OR (p_evidence IS NOT NULL AND (p_evidence COLLATE "C" !~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$' OR position('://' in p_evidence)>0))
+ OR p_canonical IS NULL OR octet_length(p_canonical)>65536 THEN RAISE EXCEPTION USING ERRCODE='AC005',MESSAGE='access_command_invalid'; END IF;
+ payload:=jsonb_build_object('account_id',p_account,'permission',p_permission)||CASE WHEN p_absent THEN jsonb_build_object('expected_absent',true) ELSE jsonb_build_object('grant_id',p_grant,'expected_revision',p_revision) END;
+ expected:=jsonb_build_object('command',p_command,'evidence_ref',p_evidence,'operation_id',p_operation,'payload',payload,'reason_code',p_reason,'schema_version',1,'scope',jsonb_build_object('kind','platform'));
+ BEGIN doc:=convert_from(p_canonical,'UTF8')::jsonb;EXCEPTION WHEN OTHERS THEN RAISE EXCEPTION USING ERRCODE='AC005',MESSAGE='access_command_invalid';END;
+ canonical:='{"command":'||to_json(p_command)::text||',"evidence_ref":'||coalesce(to_json(p_evidence)::text,'null')||',"operation_id":'||to_json(p_operation::text)::text||',"payload":{"account_id":'||to_json(p_account::text)::text||','||CASE WHEN p_absent THEN '"expected_absent":true,' ELSE '"expected_revision":'||to_json(p_revision)::text||',"grant_id":'||to_json(p_grant::text)::text||',' END||'"permission":'||to_json(p_permission)::text||'},"reason_code":'||to_json(p_reason)::text||',"schema_version":1,"scope":{"kind":"platform"}}';
+ IF doc IS DISTINCT FROM expected OR convert_from(p_canonical,'UTF8') IS DISTINCT FROM canonical THEN RAISE EXCEPTION USING ERRCODE='AC005',MESSAGE='access_command_invalid';END IF;
+ SELECT p.app_id INTO app FROM access.permissions p WHERE p.permission=p_permission AND p.scope_kind='account';
+ executor:=access.account_grant_authority(p_command,app,p_account);
+ IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ IF app IS NULL THEN RAISE EXCEPTION USING ERRCODE='AC003',MESSAGE='access_operation_conflict';END IF;
+ PERFORM set_config('app.context_kind','setup',true),set_config('app.account_id','',true),set_config('app.org_id','',true),set_config('app.actor_id',executor::text,true),set_config('app.target_account_id',p_account::text,true);
+ -- Observe the protected Identity projection before any local coordination/write locks.
+ IF p_command='account_grant.assign' THEN
+ observed:=clock_timestamp(); SELECT t.actor_id INTO observed_actor FROM identity.account_grant_target(p_account) t WHERE t.account_id=p_account;
+ IF observed_actor IS NULL THEN RAISE EXCEPTION USING ERRCODE='AC004',MESSAGE='access_verification_unavailable';END IF;END IF;
+ lock_document:='{"caller_id":'||to_json(executor::text)::text||',"caller_kind":"actor","command_type":'||to_json(p_command)::text||',"lock_version":1,"operation_id":'||to_json(p_operation::text)::text||',"owner_schema":"access","scope_id":null,"scope_kind":"platform"}';
+ BEGIN PERFORM pg_advisory_xact_lock(access.command_lock(lock_document));EXCEPTION WHEN lock_not_available THEN RAISE EXCEPTION USING ERRCODE='AC001',MESSAGE='access_operation_busy';END;
+ PERFORM pg_advisory_xact_lock(access.command_lock('access:operator-authority:v1:'||session_user::text));
+ IF executor IS DISTINCT FROM access.account_grant_authority(p_command,app,p_account) THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ SELECT * INTO saved FROM access.operation_outcome o WHERE o.executor_actor_id=executor AND o.operation_id=p_operation;
+ IF saved.id IS NOT NULL THEN
+ IF saved.command_type IS DISTINCT FROM p_command OR saved.scope_kind IS DISTINCT FROM 'platform' OR saved.scope_id IS NOT NULL OR saved.fingerprint<>sha256(p_canonical) THEN RAISE EXCEPTION USING ERRCODE='AC003',MESSAGE='access_operation_conflict';END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;RETURN;END IF;
+ PERFORM pg_advisory_xact_lock(access.command_lock('access:account-grant:v1:'||p_account::text||':'||p_permission));
+ IF executor IS DISTINCT FROM access.account_grant_authority(p_command,app,p_account) THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ IF p_command='account_grant.assign' AND clock_timestamp()-observed>=interval '5 seconds' THEN RAISE EXCEPTION USING ERRCODE='AC004',MESSAGE='access_verification_unavailable';END IF;
+ SELECT * INTO bound FROM access.account_grants g WHERE g.account_id=p_account AND g.permission=p_permission FOR UPDATE;
+ IF (p_absent AND bound.id IS NOT NULL) OR (NOT p_absent AND (bound.id IS NULL OR bound.id IS DISTINCT FROM p_grant OR bound.revision::text IS DISTINCT FROM p_revision)) THEN RAISE EXCEPTION USING ERRCODE='AC003',MESSAGE='access_operation_conflict';END IF;
+ previous:=CASE WHEN bound.id IS NULL THEN NULL ELSE jsonb_build_object('revoked_at',bound.revoked_at,'revision',bound.revision::text) END;
+ IF bound.id IS NULL THEN
+ INSERT INTO access.account_grants(id,account_id,permission,created_by,updated_by) VALUES(gen_random_uuid(),p_account,p_permission,executor,executor) RETURNING * INTO bound;disposition:='created';
+ ELSIF (p_command='account_grant.assign' AND bound.revoked_at IS NULL) OR (p_command='account_grant.revoke' AND bound.revoked_at IS NOT NULL) THEN disposition:='unchanged';
+ ELSE
+ IF bound.revision=9223372036854775807 THEN RAISE EXCEPTION USING ERRCODE='AC003',MESSAGE='access_operation_conflict';END IF;
+ UPDATE access.account_grants g SET revoked_at=CASE WHEN p_command='account_grant.assign' THEN NULL ELSE statement_timestamp() END WHERE g.id=bound.id RETURNING * INTO bound;disposition:='changed';END IF;
+ event:=CASE WHEN disposition='unchanged' THEN NULL ELSE gen_random_uuid() END;
+ BEGIN
+ INSERT INTO access.operation_outcome(id,executor_actor_id,operation_id,command_type,scope_kind,scope_id,command_version,fingerprint_version,fingerprint_algorithm,fingerprint,result_version,result,verified_account_actor_id,target_observed_at)
+ VALUES(gen_random_uuid(),executor,p_operation,p_command,'platform',NULL,1,1,'sha256',sha256(p_canonical),1,jsonb_build_object('target',jsonb_build_object('grant_id',bound.id,'account_id',p_account,'permission',p_permission),'disposition',disposition,'revision',bound.revision::text,'event_id',event),observed_actor,observed) RETURNING * INTO saved;
+ EXCEPTION WHEN unique_violation THEN
+ GET STACKED DIAGNOSTICS violated=CONSTRAINT_NAME;
+ IF violated='operation_outcome_executor_actor_id_operation_id_key' THEN RAISE EXCEPTION USING ERRCODE='AC003',MESSAGE='access_operation_conflict';END IF;
+ RAISE;
+ END;
+ IF event IS NOT NULL THEN
+ INSERT INTO access.business_event(event_id,event_type,event_version,scope_kind,scope_id,executor_actor_id,operation_id,outcome_id,target,transition,reason_code,evidence_ref)
+ VALUES(event,CASE WHEN p_command='account_grant.assign' THEN 'access.account_grant_assigned' ELSE 'access.account_grant_revoked' END,1,'platform',NULL,executor,p_operation,saved.id,saved.result->'target',jsonb_build_object('before',previous,'after',jsonb_build_object('revoked_at',bound.revoked_at,'revision',bound.revision::text)),p_reason,p_evidence);END IF;
+ IF executor IS DISTINCT FROM access.account_grant_authority(p_command,app,p_account) THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;
+END $f$;
+CREATE FUNCTION access.account_grant_outcome(p_operation uuid,p_command text,p_account uuid,p_permission text,p_grant uuid)
+RETURNS TABLE(result jsonb,command_version integer,result_version integer,committed_at timestamptz)
+LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
+DECLARE executor uuid;app text;saved access.operation_outcome;lock_document text;
+BEGIN
+ IF current_setting('transaction_isolation')<>'read committed' OR p_operation IS NULL OR p_operation='00000000-0000-0000-0000-000000000000'
+ OR p_account IS NULL OR p_account='00000000-0000-0000-0000-000000000000' OR p_command IS NULL OR p_command NOT IN ('account_grant.assign','account_grant.revoke')
+ OR p_permission IS NULL OR octet_length(p_permission) NOT BETWEEN 1 AND 200 OR octet_length(p_permission)<>length(p_permission)
+ OR (p_command='account_grant.assign' AND p_grant IS NOT NULL) OR (p_command='account_grant.revoke' AND (p_grant IS NULL OR p_grant='00000000-0000-0000-0000-000000000000')) THEN RAISE EXCEPTION USING ERRCODE='AC005',MESSAGE='access_command_invalid';END IF;
+ SELECT p.app_id INTO app FROM access.permissions p WHERE p.permission=p_permission AND p.scope_kind='account';
+ executor:=access.account_grant_authority(p_command,app,p_account);
+ IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ PERFORM set_config('app.context_kind','setup',true),set_config('app.account_id','',true),set_config('app.org_id','',true),set_config('app.actor_id',executor::text,true),set_config('app.target_account_id',p_account::text,true);
+ lock_document:='{"caller_id":'||to_json(executor::text)::text||',"caller_kind":"actor","command_type":'||to_json(p_command)::text||',"lock_version":1,"operation_id":'||to_json(p_operation::text)::text||',"owner_schema":"access","scope_id":null,"scope_kind":"platform"}';
+ BEGIN PERFORM pg_advisory_xact_lock(access.command_lock(lock_document));EXCEPTION WHEN lock_not_available THEN RAISE EXCEPTION USING ERRCODE='AC001',MESSAGE='access_operation_busy';END;
+ PERFORM pg_advisory_xact_lock(access.command_lock('access:operator-authority:v1:'||session_user::text));
+ IF executor IS DISTINCT FROM access.account_grant_authority(p_command,app,p_account) THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ SELECT * INTO saved FROM access.operation_outcome o WHERE o.scope_kind='platform' AND o.scope_id IS NULL AND o.command_type=p_command AND o.executor_actor_id=executor AND o.operation_id=p_operation;
+ IF saved.id IS NULL THEN RETURN;END IF;
+ IF saved.result->'target'->>'account_id' IS DISTINCT FROM p_account::text OR saved.result->'target'->>'permission' IS DISTINCT FROM p_permission
+ OR (p_command='account_grant.revoke' AND saved.result->'target'->>'grant_id' IS DISTINCT FROM p_grant::text) THEN RAISE EXCEPTION USING ERRCODE='AC002',MESSAGE='access_denied';END IF;
+ RETURN QUERY SELECT saved.result,saved.command_version,saved.result_version,saved.committed_at;
+END $f$;
+REVOKE ALL ON FUNCTION access.change_account_grant(uuid,text,uuid,text,uuid,boolean,text,text,text,bytea),access.account_grant_outcome(uuid,text,uuid,text,uuid) FROM PUBLIC;
+GRANT EXECUTE ON FUNCTION access.change_account_grant(uuid,text,uuid,text,uuid,boolean,text,text,text,bytea),access.account_grant_outcome(uuid,text,uuid,text,uuid) TO access_operator;
+RESET ROLE;
+CREATE CONSTRAINT TRIGGER account_grant_required_change AFTER INSERT OR UPDATE ON access.account_grants DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION access.require_account_grant_change();
+REVOKE CREATE ON SCHEMA access FROM access_command_owner,access_operator_authority_owner;
+'''
+
+# Extend the delivered trigger body with an early account branch. Historical branches
+# remain byte-for-byte intact, so existing organization command semantics stay owned.
+EVIDENCE_BRANCH=r'''
+ IF TG_OP='INSERT' THEN
+  IF TG_TABLE_NAME='operation_outcome' THEN
+   account_command:=NEW.command_type IN ('account_grant.assign','account_grant.revoke');
+  ELSIF TG_TABLE_NAME='business_event' THEN
+   account_command:=NEW.event_type IN ('access.account_grant_assigned','access.account_grant_revoked');
+  END IF;
+ END IF;
+ IF account_command THEN
+  IF current_user<>'access_command_owner' THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_command_owner_required';END IF;
+  IF TG_TABLE_NAME='operation_outcome' THEN
+   SELECT * INTO account_bound FROM access.account_grants g WHERE g.id=(NEW.result->'target'->>'grant_id')::uuid;
+   SELECT p.app_id INTO account_app FROM access.permissions p WHERE p.permission=account_bound.permission AND p.scope_kind='account';
+   account_executor:=access.account_grant_authority(NEW.command_type,account_app,account_bound.account_id);
+   IF account_executor IS NULL OR account_executor IS DISTINCT FROM NEW.executor_actor_id OR account_bound.id IS NULL
+   OR NEW.scope_kind<>'platform' OR NEW.scope_id IS NOT NULL
+   OR NEW.result IS DISTINCT FROM jsonb_build_object('target',jsonb_build_object('grant_id',account_bound.id,'account_id',account_bound.account_id,'permission',account_bound.permission),'disposition',NEW.result->>'disposition','revision',account_bound.revision::text,'event_id',NEW.result->'event_id')
+   OR NEW.result->>'disposition' IS NULL OR NEW.result->>'disposition' NOT IN ('created','changed','unchanged')
+   OR (NEW.command_type='account_grant.revoke' AND (NEW.result->>'disposition'='created' OR account_bound.revoked_at IS NULL OR NEW.verified_account_actor_id IS NOT NULL OR NEW.target_observed_at IS NOT NULL))
+   OR (NEW.command_type='account_grant.assign' AND (account_bound.revoked_at IS NOT NULL OR NEW.verified_account_actor_id IS NULL OR NEW.verified_account_actor_id='00000000-0000-0000-0000-000000000000'
+   OR NEW.target_observed_at IS NULL OR NOT isfinite(NEW.target_observed_at) OR NEW.target_observed_at>clock_timestamp() OR clock_timestamp()-NEW.target_observed_at>=interval '5 seconds'))
+   OR NEW.verified_membership_revision IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_account_result_invalid';END IF;
+   IF NEW.result->>'disposition' IN ('created','changed') THEN
+    IF (NEW.result->>'event_id')::uuid IS NULL OR (NEW.result->>'event_id')::uuid='00000000-0000-0000-0000-000000000000'
+    OR account_bound.updated_by IS DISTINCT FROM account_executor OR account_bound.updated_at IS DISTINCT FROM statement_timestamp()
+    OR (NEW.result->>'disposition'='created' AND (account_bound.revision<>1 OR account_bound.created_by IS DISTINCT FROM account_executor OR account_bound.created_at IS DISTINCT FROM statement_timestamp()))
+    OR (NEW.result->>'disposition'='changed' AND account_bound.revision<2) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_account_result_invalid';END IF;
+   ELSIF NEW.result->>'event_id' IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_unchanged_event_invalid';END IF;
+   NEW.committed_at:=statement_timestamp();
+  ELSE
+   SELECT * INTO account_saved FROM access.operation_outcome o WHERE o.id=NEW.outcome_id;
+   SELECT * INTO account_bound FROM access.account_grants g WHERE g.id=(account_saved.result->'target'->>'grant_id')::uuid;
+   IF account_saved.id IS NULL OR account_saved.command_type NOT IN ('account_grant.assign','account_grant.revoke')
+   OR NEW.event_id IS DISTINCT FROM (account_saved.result->>'event_id')::uuid OR NEW.executor_actor_id IS DISTINCT FROM account_saved.executor_actor_id
+   OR NEW.operation_id IS DISTINCT FROM account_saved.operation_id OR NEW.target IS DISTINCT FROM account_saved.result->'target'
+   OR NEW.scope_kind<>'platform' OR NEW.scope_id IS NOT NULL OR account_saved.result->>'disposition' NOT IN ('created','changed')
+   OR NEW.event_type IS DISTINCT FROM (CASE WHEN account_saved.command_type='account_grant.assign' THEN 'access.account_grant_assigned' ELSE 'access.account_grant_revoked' END)
+   OR NEW.transition IS DISTINCT FROM jsonb_build_object('before',NEW.transition->'before','after',jsonb_build_object('revoked_at',account_bound.revoked_at,'revision',account_bound.revision::text))
+   OR (account_saved.result->>'disposition'='created' AND NEW.transition->'before' IS DISTINCT FROM 'null'::jsonb)
+   OR (account_saved.result->>'disposition'='changed' AND (NEW.transition->'before' IS DISTINCT FROM jsonb_build_object('revoked_at',NEW.transition->'before'->'revoked_at','revision',(account_bound.revision-1)::text)))
+   OR account_bound.updated_by IS DISTINCT FROM account_saved.executor_actor_id OR account_bound.updated_at IS DISTINCT FROM account_saved.committed_at THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='access_account_event_invalid';END IF;
+   NEW.created_at:=account_saved.committed_at;
+  END IF;RETURN NEW;
+ END IF;
+'''
+
+def upgrade():
+    connection=op.get_bind()
+    from access_baseline import verify_catalog,verify_operator_roles
+    verify_operator_roles(connection)
+    verify_catalog(connection,'access_0016')
+    connection.exec_driver_sql(SQL,execution_options={'no_parameters':True})
+    definition=connection.exec_driver_sql("SELECT pg_get_functiondef('access.guard_command_evidence()'::regprocedure)").scalar_one()
+    definition=definition.replace('BEGIN\n','DECLARE account_bound access.account_grants;account_saved access.operation_outcome;account_app text;account_executor uuid;account_command boolean:=false;\nBEGIN\n'+EVIDENCE_BRANCH,1)
+    # Existing function already has a DECLARE block; append declarations to it.
+    definition=definition.replace('DECLARE account_bound','account_bound')
+    connection.exec_driver_sql(definition,execution_options={'no_parameters':True})
+    definition=connection.exec_driver_sql("SELECT pg_get_functiondef('access.require_command_event()'::regprocedure)").scalar_one()
+    definition=definition.replace("NEW.command_type='grant.assign'","NEW.command_type IN ('grant.assign','account_grant.assign')")
+    connection.exec_driver_sql('GRANT CREATE ON SCHEMA access TO access_command_owner; SET LOCAL ROLE access_command_owner')
+    connection.exec_driver_sql(definition,execution_options={'no_parameters':True})
+    connection.exec_driver_sql('RESET ROLE; REVOKE CREATE ON SCHEMA access FROM access_command_owner')
+    # Clear any inherited/default grants on the new routines, then restore only
+    # the required callable boundaries. Never change owner-wide default ACLs.
+    connection.exec_driver_sql(r'''DO $acl$
+DECLARE r record;a record;grantee text;
+BEGIN FOR r IN SELECT p.proowner owner,p.proacl acl,p.oid::regprocedure::text object FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
+ WHERE n.nspname='access' AND p.proname IN ('account_grant_authority','guard_account_grant','require_account_grant_change','change_account_grant','account_grant_outcome') LOOP
+ EXECUTE format('SET LOCAL ROLE %I',pg_get_userbyid(r.owner));
+ EXECUTE format('REVOKE ALL ON FUNCTION %s FROM PUBLIC',r.object);
+ FOR a IN SELECT DISTINCT x.grantee FROM aclexplode(r.acl) x WHERE x.grantee<>r.owner LOOP
+ grantee:=CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(a.grantee)) END;
+ EXECUTE format('REVOKE ALL ON FUNCTION %s FROM %s',r.object,grantee);END LOOP;RESET ROLE;END LOOP;END $acl$;
+SET LOCAL ROLE access_operator_authority_owner;
+GRANT EXECUTE ON FUNCTION access.account_grant_authority(text,text,uuid) TO access_command_owner;
+RESET ROLE;
+SET LOCAL ROLE access_command_owner;
+GRANT EXECUTE ON FUNCTION access.change_account_grant(uuid,text,uuid,text,uuid,boolean,text,text,text,bytea),access.account_grant_outcome(uuid,text,uuid,text,uuid) TO access_operator;
+RESET ROLE;
+''',execution_options={'no_parameters':True})
+
+def downgrade():raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
--- a/services/access/operator_cli.py
+++ b/services/access/operator_cli.py
@@ -44,7 +44,7 @@
     if type(result) is not dict or set(result) != {'command','target','disposition','revision','event_id'} or result['command'] != command:
         raise ValueError()
     # Reuse the protected adapter's typed stored-result validator.
-    (access_operator if command in ('application.register','permission.register','entry_permission.register','application.set_enabled','organization_application.configure','grant.assign','grant.revoke') else adapter)._receipt(({k:v for k,v in result.items() if k != 'command'}, 1, 1, instant), operation_id, command)
+    (access_operator if command in ('application.register','permission.register','entry_permission.register','application.set_enabled','organization_application.configure','grant.assign','grant.revoke','account_grant.assign','account_grant.revoke') else adapter)._receipt(({k:v for k,v in result.items() if k != 'command'}, 1, 1, instant), operation_id, command)
     return value
 
 
@@ -241,6 +241,16 @@
     return value | dict(org_id=_uuid(value['org_id']),account_id=_uuid(value['account_id']))
 
 
+def _account_grant_outcome_context(value):
+    if type(value) is not dict or value.get('command') not in ('account_grant.assign','account_grant.revoke'):
+        raise ValueError()
+    required={'command','account_id','permission'} | ({'grant_id'} if value['command']=='account_grant.revoke' else set())
+    if set(value)!=required or not access_operator.valid_permission(value['permission']):raise ValueError()
+    result=value | dict(account_id=_uuid(value['account_id']))
+    if 'grant_id' in result:result['grant_id']=_uuid(result['grant_id'])
+    return result
+
+
 def access_worker(request):
     action,path,value,operation_id,owner = request
     if owner != 'access':
@@ -249,9 +259,11 @@
     if action == 'execute':
         body = value.encode('utf-8')
         command = access_operator_input.parse_command(body)
-        if not isinstance(command,(access_operator_input.RegisterApplicationCommand,access_operator_input.RegisterPermissionCommand,access_operator_input.RegisterEntryPermissionCommand,access_operator_input.SetApplicationEnabledCommand,access_operator_input.ConfigureOrganizationApplicationCommand,access_operator_input.AssignGrantCommand,access_operator_input.RevokeGrantCommand)) or _uuid(command.operation_id) != operation_id:
+        if not isinstance(command,(access_operator_input.RegisterApplicationCommand,access_operator_input.RegisterPermissionCommand,access_operator_input.RegisterEntryPermissionCommand,access_operator_input.SetApplicationEnabledCommand,access_operator_input.ConfigureOrganizationApplicationCommand,access_operator_input.AssignGrantCommand,access_operator_input.RevokeGrantCommand,access_operator_input.AssignAccountGrantCommand,access_operator_input.RevokeAccountGrantCommand)) or _uuid(command.operation_id) != operation_id:
             raise ValueError()
         context = None
+    elif action == 'outcome' and type(value) is dict and value.get('command') in ('account_grant.assign','account_grant.revoke'):
+        context = _account_grant_outcome_context(value)
     elif action == 'outcome' and type(value) is dict and value.get('command') in ('grant.assign','grant.revoke'):
         context = _grant_outcome_context(value)
     elif action == 'outcome' and type(value) is dict and value.get('command') in ('application.register','permission.register','entry_permission.register','application.set_enabled','organization_application.configure') and set(value) == ({'command','app_id','permission'} if value['command'] in ('permission.register','entry_permission.register') else {'command','app_id','org_id'} if value['command']=='organization_application.configure' else {'command','app_id'}):
@@ -306,10 +318,13 @@
             body = dev.read(Path(os.path.abspath(args.command_file)))
             command = access_operator_input.parse_command(body)
             operation_id = _uuid(command.operation_id)
-            if not isinstance(command,(access_operator_input.RegisterApplicationCommand,access_operator_input.RegisterPermissionCommand,access_operator_input.RegisterEntryPermissionCommand,access_operator_input.SetApplicationEnabledCommand,access_operator_input.ConfigureOrganizationApplicationCommand,access_operator_input.AssignGrantCommand,access_operator_input.RevokeGrantCommand)):
+            if not isinstance(command,(access_operator_input.RegisterApplicationCommand,access_operator_input.RegisterPermissionCommand,access_operator_input.RegisterEntryPermissionCommand,access_operator_input.SetApplicationEnabledCommand,access_operator_input.ConfigureOrganizationApplicationCommand,access_operator_input.AssignGrantCommand,access_operator_input.RevokeGrantCommand,access_operator_input.AssignAccountGrantCommand,access_operator_input.RevokeAccountGrantCommand)):
                 raise adapter.OperatorError('command_unsupported',operation_id)
             value = body.decode('utf-8')
-            if command.command in ('grant.assign','grant.revoke'):
+            if command.command in ('account_grant.assign','account_grant.revoke'):
+                expected=dict(account_id=_uuid(command.payload.account_id),permission=command.payload.permission)
+                if hasattr(command.payload,'grant_id'):expected['grant_id']=_uuid(command.payload.grant_id)
+            elif command.command in ('grant.assign','grant.revoke'):
                 expected = dict(org_id=_uuid(command.scope.org_id),account_id=_uuid(command.payload.account_id),
                     membership_id=command.payload.membership_id,permission=command.payload.permission)
                 if command.command=='grant.revoke':expected['grant_id']=command.payload.grant_id
@@ -322,7 +337,10 @@
             if args.command_file is not None:
                 raise ValueError()
             command_name = args.command
-            if args.command in ('grant.assign','grant.revoke'):
+            if args.command in ('account_grant.assign','account_grant.revoke'):
+                if any(v is not None for v in (args.app_id,args.org_id,args.membership_id)) or (args.command=='account_grant.assign' and args.grant_id is not None):raise ValueError()
+                value=_account_grant_outcome_context(dict(command=args.command,account_id=args.account_id,permission=args.permission,**({'grant_id':args.grant_id} if args.command=='account_grant.revoke' else {})))
+            elif args.command in ('grant.assign','grant.revoke'):
                 if args.app_id is not None or (args.command=='grant.assign' and args.grant_id is not None):
                     raise ValueError()
                 value = _grant_outcome_context(dict(command=args.command,org_id=args.org_id,
--- /dev/null
+++ b/services/access/tests/qualify_account_grants.py
@@ -0,0 +1,194 @@
+"""Native controlled-account proof on one explicit root-prepared Leave fixture.
+
+Never creates databases, roles, Auth users, authority, references or application setup.
+The root supplies a fresh isolated fixture and retains earlier frames on failure.
+"""
+import argparse
+from concurrent.futures import ThreadPoolExecutor
+from dataclasses import asdict
+from hashlib import sha256
+import json
+import os
+from pathlib import Path
+import re
+import stat
+import subprocess
+import sys
+from uuid import uuid4
+
+ROOT=Path(__file__).resolve().parents[3]
+sys.path.insert(0,str(ROOT/'services/access'))
+sys.path.insert(0,str(Path(__file__).parent))
+import psycopg
+from sqlalchemy import create_engine,text
+from sqlalchemy.engine import make_url
+from sqlalchemy.pool import NullPool
+from access_operator import execute,outcome
+from identity_operator import OperatorError
+from identity_native_guard import guard,RUN
+
+REQUIRED={'database','port','run_id','container','network','operator_url','runtime_url','migrator_url','identity_migrator_url','account_id','other_account_id','executor_actor_id','permission','org_permission','org_id','membership_id','target_file'}
+OPTIONAL={'inactive_account_id','replacement_account_id','same_person_account_id'}
+
+def load(path):
+    path=Path(path)
+    if path.is_symlink() or path.parent.is_symlink() or stat.S_IMODE(path.stat().st_mode)!=0o600 or path.stat().st_uid!=os.getuid():raise ValueError('fixture_invalid')
+    value=json.loads(path.read_bytes())
+    if type(value) is not dict or not REQUIRED<=set(value) or set(value)-REQUIRED-OPTIONAL:raise ValueError('fixture_invalid')
+    if value['run_id']!=RUN or value['port']!=55582 or re.fullmatch('aca_88a737ddad7b_[0-9a-f]{8}',value['database']) is None:raise ValueError('fixture_invalid')
+    for key,role in [('operator_url','access_operator'),('runtime_url','access_runtime'),('migrator_url','access_migrator'),('identity_migrator_url','identity_migrator')]:
+        url=make_url(value[key])
+        if (url.drivername,url.host,url.port,url.database,url.username,bool(url.query))!=('postgresql','127.0.0.1',55582,value['database'],role,False):raise ValueError('fixture_invalid')
+    return value
+
+def engine(url):return create_engine(make_url(url).set(drivername='postgresql+psycopg'),poolclass=NullPool,hide_parameters=True,connect_args=dict(connect_timeout=3,options='-c statement_timeout=5000 -c lock_timeout=2000'))
+
+class Proof:
+    def __init__(self,f,output):
+        self.f=f;self.output=Path(output);self.checks=[];self.operation_ids=[]
+        self.fd=os.open(str(output)+'.attempts.jsonl',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
+    def record(self,value):
+        data=memoryview((json.dumps(value,sort_keys=True)+'\n').encode())
+        while data:
+            written=os.write(self.fd,data)
+            if written<=0:raise OSError('journal_incomplete')
+            data=data[written:]
+        os.fsync(self.fd)
+    def stage(self,name):self.checks.append(name);self.record(dict(stage=name,status='passed'))
+    def command(self,name='account_grant.assign',account=None,**payload):
+        operation=str(uuid4());self.operation_ids.append(operation)
+        return dict(schema_version=1,operation_id=operation,command=name,scope=dict(kind='platform'),payload=dict(account_id=account or self.f['account_id'],permission=self.f['permission'],**payload),reason_code='synthetic_fixture')
+    def run_command(self,doc,expected=None):
+        self.record(dict(operation_id=doc['operation_id'],command=doc['command'],status='attempting',expected=expected or 'committed'))
+        e=engine(self.f['operator_url'])
+        try:
+            with e.connect() as c:
+                assert c.execute(text('SELECT session_user,current_user')).one()==('access_operator','access_operator');c.rollback()
+                try:r=execute(c,json.dumps(doc).encode())
+                except OperatorError as error:
+                    assert error.code==expected,'unexpected_operator_refusal_'+error.code
+                    self.record(dict(operation_id=doc['operation_id'],status='refused',code=error.code));return None
+            assert expected is None,'unexpected_operator_success'
+            self.record(dict(operation_id=doc['operation_id'],status='committed',disposition=r.result.disposition,revision=r.result.revision));return r
+        finally:e.dispose()
+    def owner(self,query,parameters=()):
+        with psycopg.connect(self.f['migrator_url'],connect_timeout=3) as c:return c.execute(query,parameters).fetchall()
+    def denial(self,url,query,parameters=()):
+        with psycopg.connect(url,connect_timeout=3) as c:
+            try:c.execute(query,parameters)
+            except psycopg.Error as error:
+                assert error.sqlstate in ('42501','23514','AC002'),'unexpected_native_denial_state';return
+            raise AssertionError('native_denial_missing')
+    def run(self):
+        first=self.command(expected_absent=True);created=self.run_command(first)
+        assert created.result.disposition=='created' and created.result.revision=='1'
+        grant=created.result.target.grant_id
+        assert self.run_command(first)==created
+        self.run_command({**first,'reason_code':'setup_correction'},'operation_conflict')
+        self.run_command(self.command(expected_absent=True),'operation_conflict')
+        unchanged=self.run_command(self.command(grant_id=grant,expected_revision='1'))
+        assert unchanged.result.disposition=='unchanged' and unchanged.result.event_id is None
+        reused=dict(first,command='account_grant.revoke',payload=dict(account_id=self.f['account_id'],permission=self.f['permission'],grant_id=grant,expected_revision='1'))
+        self.run_command(reused,'operation_conflict')
+        self.stage('create-exact-retry-input-and-cross-command-conflict-absence-and-unchanged')
+        self.run_command(self.command(grant_id=str(uuid4()),expected_revision='1'),'operation_conflict')
+        self.run_command(self.command(grant_id=grant,expected_revision='2'),'operation_conflict')
+        # Real concurrent revisions: one revoke changes, the other is stale.
+        race=[self.command('account_grant.revoke',grant_id=grant,expected_revision='1') for _ in range(2)]
+        def attempt(doc):
+            e=engine(self.f['operator_url'])
+            try:
+                with e.connect() as c:
+                    try:return execute(c,json.dumps(doc).encode())
+                    except OperatorError as error:return error.code
+            finally:e.dispose()
+        self.record(dict(stage='concurrent-revoke',operations=[x['operation_id'] for x in race],status='attempting'))
+        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(attempt,race))
+        assert sum(not isinstance(r,str) for r in results)==1 and 'operation_conflict' in results
+        changed=next(r for r in results if not isinstance(r,str));assert changed.result.revision=='2'
+        winner=next(doc for doc,r in zip(race,results) if not isinstance(r,str))
+        assert self.run_command(winner)==changed
+        self.stage('concurrent-exact-revision-single-revoke-and-retry')
+        regrant=self.run_command(self.command(grant_id=grant,expected_revision='2'))
+        assert regrant.result.disposition=='changed' and regrant.result.revision=='3' and regrant.result.target.grant_id==grant
+        assert self.run_command(winner)==changed
+        self.run_command(self.command('account_grant.revoke',grant_id=grant,expected_revision='2'),'operation_conflict')
+        self.stage('retained-id-regrant-and-delayed-revoke-protection')
+        # Selected other account must not be exposed by receipt lookup, including
+        # a reused connection whose previous call installed transaction context.
+        e=engine(self.f['operator_url'])
+        try:
+            with e.connect() as c:
+                assert outcome(c,first['operation_id'],command=first['command'],account_id=self.f['account_id'],permission=self.f['permission'])==created
+                try:outcome(c,first['operation_id'],command=first['command'],account_id=self.f['other_account_id'],permission=self.f['permission'])
+                except OperatorError as error:assert error.code=='access_denied'
+                else:raise AssertionError('foreign_outcome_disclosed')
+                assert c.execute(text("SELECT nullif(current_setting('app.target_account_id',true),'') IS NULL")).scalar_one();c.rollback()
+        finally:e.dispose()
+        self.stage('scoped-outcome-and-connection-reuse-context-reset')
+        self.denial(self.f['runtime_url'],'CREATE TABLE access.account_grant_forbidden(id integer)')
+        with psycopg.connect(self.f['runtime_url'],connect_timeout=3) as c:
+            assert c.execute('SELECT session_user,current_user').fetchone()==('access_runtime','access_runtime')
+            assert c.execute('SELECT id FROM access.account_grants').fetchall()==[];c.commit()
+            c.execute("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',%s,true)",(self.f['account_id'],))
+            assert c.execute('SELECT id::text,account_id::text FROM access.account_grants').fetchall()==[(grant,self.f['account_id'])];c.commit()
+            assert c.execute('SELECT id FROM access.account_grants').fetchall()==[];c.rollback()
+            c.execute("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',%s,true)",(self.f['other_account_id'],))
+            assert c.execute('SELECT id FROM access.account_grants').fetchall()==[];c.rollback()
+            assert c.execute('SELECT id FROM access.account_grants').fetchall()==[]
+        self.denial(self.f['runtime_url'],'UPDATE access.account_grants SET revoked_at=statement_timestamp()')
+        self.stage('forced-rls-own-account-read-commit-rollback-and-pooled-context-reset')
+        self.denial(self.f['runtime_url'],'SELECT * FROM access.account_grant_outcome(%s,%s,%s,%s,NULL)',(first['operation_id'],first['command'],self.f['account_id'],self.f['permission']))
+        self.denial(self.f['operator_url'],'SELECT * FROM identity.account_grant_target(%s)',(self.f['account_id'],))
+        self.denial(self.f['operator_url'],'UPDATE access.account_grants SET revoked_at=statement_timestamp() WHERE id=%s',(grant,))
+        self.stage('actual-original-runtime-and-operator-direct-permission-denials')
+        mismatch=self.command(expected_absent=True);mismatch['payload']['permission']=self.f['org_permission']
+        self.run_command(mismatch,'access_denied')
+        foreign=self.command(account=self.f['other_account_id'],expected_absent=True)
+        self.run_command(foreign,'access_denied')
+        self.stage('organization-scope-mismatch-and-exact-target-authority')
+        for key in ('same_person_account_id','replacement_account_id'):
+            if key in self.f:
+                # Explicit exact authority for these accounts is fixture-owned.
+                other=self.run_command(self.command(account=self.f[key],expected_absent=True))
+                assert other.result.target.account_id==self.f[key] and other.result.target.grant_id!=grant
+                self.stage(key+'-independent-grant')
+        if 'inactive_account_id' in self.f:
+            self.run_command(self.command(account=self.f['inactive_account_id'],expected_absent=True),'operation_verification_unavailable')
+            self.stage('inactive-account-assignment-refused')
+        # CLI executes the next exact state transition in the isolated child.
+        cli=self.command('account_grant.revoke',grant_id=grant,expected_revision='3')
+        command_path=self.output.with_suffix('.command.json');command_path.write_text(json.dumps(cli));command_path.chmod(0o600)
+        child=subprocess.run([sys.executable,'-I','-B',str(ROOT/'services/access/operator_cli.py'),'execute','--owner','access','--target',self.f['target_file'],'--command-file',str(command_path)],capture_output=True,timeout=20,env={'PATH':'/usr/bin:/bin'})
+        assert child.returncode==0,'isolated_cli_failed'
+        response=json.loads(child.stdout);assert response['operation_id']==cli['operation_id'] and response['result']['revision']=='4'
+        recovered=subprocess.run([sys.executable,'-I','-B',str(ROOT/'services/access/operator_cli.py'),'outcome','--owner','access','--target',self.f['target_file'],'--operation-id',cli['operation_id'],'--command','account_grant.revoke','--account-id',self.f['account_id'],'--permission',self.f['permission'],'--grant-id',grant],capture_output=True,timeout=20,env={'PATH':'/usr/bin:/bin'})
+        assert recovered.returncode==0 and json.loads(recovered.stdout)==response,'isolated_cli_recovery_failed'
+        self.stage('isolated-cli-exact-transition-and-same-operation-outcome-recovery')
+        rows=self.owner('SELECT o.operation_id::text,o.result,e.event_id::text FROM access.operation_outcome o LEFT JOIN access.business_event e ON e.outcome_id=o.id WHERE o.operation_id=ANY(%s::uuid[])',(self.operation_ids,))
+        assert rows and all((r['event_id'] is None and event is None) if r['disposition']=='unchanged' else r['event_id']==event for _,r,event in rows)
+        assert len({op for op,_,_ in rows})==len(rows)
+        assert self.owner('SELECT revision,revoked_at IS NOT NULL,created_by::text,updated_by::text FROM access.account_grants WHERE id=%s',(grant,))==[(4,True,self.f['executor_actor_id'],self.f['executor_actor_id'])]
+        self.stage('exact-outcome-event-cardinality-and-server-provenance')
+        return self.checks
+
+def main():
+    if not __debug__:raise ValueError('access_qualification_optimized_python_prohibited')
+    parser=argparse.ArgumentParser();parser.add_argument('--fixture',required=True);parser.add_argument('--output',required=True);args=parser.parse_args()
+    fd=os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
+    proof=None
+    try:
+        with os.fdopen(fd,'w') as file:
+            file.write('{"status":"incomplete"}\n');file.flush();os.fsync(file.fileno())
+            proof=Proof(None,args.output)
+            target,run=guard();f=load(args.fixture)
+            import dev,native_cli
+            project=dev.project_identity(target,RUN);network=native_cli.network(target,RUN,False,run)
+            if f['container']!='supabase_db_'+project or f['network']!=network:raise ValueError('fixture_target_invalid')
+            proof.f=f
+            checks=proof.run()
+            result=dict(status='passed',checks=checks,fixture_sha256=sha256(Path(args.fixture).read_bytes()).hexdigest(),sources={str(path.relative_to(ROOT)):sha256(path.read_bytes()).hexdigest() for path in (ROOT/'services/access/access_operator.py',ROOT/'services/access/access_operator_input.py',Path(__file__))})
+            file.seek(0);json.dump(result,file,indent=2);file.write('\n');file.truncate();file.flush();os.fsync(file.fileno())
+    finally:
+        if proof is not None:os.close(proof.fd)
+if __name__=='__main__':main()
--- /dev/null
+++ b/services/access/tests/test_account_grants.py
@@ -0,0 +1,187 @@
+"""Closed general account provisioning contracts, independent from organization grants."""
+import json
+import sys
+from pathlib import Path
+from uuid import uuid4
+import pytest
+sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
+from access_operator_input import parse_command,CommandValidationError
+from access_operator import canonical_command
+
+def document(command='account_grant.assign',**payload):
+    return dict(schema_version=1,operation_id=str(uuid4()),command=command,scope={'kind':'platform'},reason_code='synthetic_fixture',payload=dict(account_id=str(uuid4()),permission='pts.use',**payload))
+
+def test_planned_account_assignment_is_typed():
+    doc=document(expected_absent=True)
+    command=parse_command(json.dumps(doc).encode())
+    assert command.command=='account_grant.assign'
+    assert json.loads(canonical_command(command))['payload']==doc['payload']
+
+def test_planned_account_update_and_revocation_require_exact_uuid_grant():
+    for name in ('account_grant.assign','account_grant.revoke'):
+        doc=document(name,grant_id=str(uuid4()),expected_revision='2')
+        assert parse_command(json.dumps(doc).encode()).payload.grant_id==doc['payload']['grant_id']
+        upper=str(uuid4()).upper();doc['payload']['grant_id']=upper
+        assert json.loads(canonical_command(parse_command(json.dumps(doc).encode())))['payload']['grant_id']==upper.lower()
+        for invalid in ('legacy-composite',None):
+            doc['payload']['grant_id']=invalid
+            with pytest.raises(CommandValidationError):parse_command(json.dumps(doc).encode())
+
+@pytest.mark.parametrize('extra',[{'actor_id':str(uuid4())},{'org_id':str(uuid4())},{'membership_id':'1'},{'grant_id':str(uuid4())},{'expected_revision':'0'}])
+def test_create_closed_payload(extra):
+    doc=document(expected_absent=True);doc['payload'].update(extra)
+    with pytest.raises(CommandValidationError):parse_command(json.dumps(doc).encode())
+
+def test_typed_account_receipt_is_closed_and_revision_checked():
+    from datetime import datetime,timezone
+    from access_operator import _receipt
+    from identity_operator import OperatorError
+    target=dict(grant_id=str(uuid4()),account_id=str(uuid4()),permission='pts.use')
+    result=dict(target=target,disposition='created',revision='1',event_id=str(uuid4()))
+    instant=datetime.now(timezone.utc)
+    assert _receipt((result,1,1,instant),str(uuid4()),'account_grant.assign').result.target.account_id==target['account_id']
+    for broken in (dict(result,revision='2'),dict(result,event_id=None),dict(result,target=dict(target,org_id=str(uuid4())))):
+        with pytest.raises(OperatorError):_receipt((broken,1,1,instant),str(uuid4()),'account_grant.assign')
+    assert _receipt((dict(result,disposition='unchanged',event_id=None),1,1,instant),str(uuid4()),'account_grant.revoke').result.event_id is None
+
+def test_outcome_rejects_organization_or_membership_selectors_before_io():
+    from access_operator import outcome
+    from identity_operator import OperatorError
+    for extra in (dict(org_id=str(uuid4())),dict(membership_id='1'),dict(app_id='pts'),dict(grant_id=str(uuid4()))):
+        with pytest.raises(OperatorError):outcome(None,str(uuid4()),command='account_grant.assign',account_id=str(uuid4()),permission='pts.use',**extra)
+
+def test_cli_account_context_is_closed():
+    from operator_cli import _account_grant_outcome_context
+    value=dict(command='account_grant.revoke',account_id=str(uuid4()),permission='pts.use',grant_id=str(uuid4()))
+    assert _account_grant_outcome_context(value)==value
+    for extra in (dict(org_id=str(uuid4())),dict(actor_id=str(uuid4())),dict(membership_id='1')):
+        with pytest.raises(ValueError):_account_grant_outcome_context(value|extra)
+
+def test_assignment_observation_precedes_local_locks_and_revoke_is_independent():
+    import importlib.util
+    path=Path(__file__).resolve().parents[1]/'migrations/versions/0017_account_grants.py'
+    spec=importlib.util.spec_from_file_location('_account_grants_migration',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    sql=module.SQL
+    command=sql[sql.index('CREATE FUNCTION access.change_account_grant('):]
+    assert command.index('account_grant_authority(p_command,app,p_account)')<command.index('identity.account_grant_target(p_account)')<command.index('pg_advisory_xact_lock')
+    assert 'IF p_command=\'account_grant.assign\' THEN' in command
+    assert 'FOREIGN KEY(permission,scope_kind) REFERENCES access.permissions(permission,scope_kind)' in sql
+    assert 'UNIQUE(account_id,permission)' in sql
+    assert 'access_required_account_grant_change_missing' in sql
+    assert 'studies_account_grant' not in sql
+    assert 'FROM identity.org_member' not in sql
+
+def test_new_identity_head_rechecks_studies_role_and_full_predecessor_sources(monkeypatch):
+    import importlib.util
+    path=Path(__file__).resolve().parents[1]/'identity-migrations/identity_account_grant_catalog.py'
+    sys.path.insert(0,str(path.parent))
+    spec=importlib.util.spec_from_file_location('_account_identity_catalog',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    import studies_migration_support as support
+    def reject(*args):raise RuntimeError('inherited_role_edge')
+    monkeypatch.setattr(support,'verify_roles',reject)
+    with pytest.raises(RuntimeError,match='inherited_role_edge'):module.verify_account_grant_catalog(None)
+    source=path.read_text()
+    for name in ('0021_studies_account_setup.py','0022_person_links.py','0023_language_preferences.py'):
+        assert name in source
+
+def test_new_access_head_rechecks_inherited_studies_roles(monkeypatch):
+    import importlib.util
+    path=Path(__file__).resolve().parents[1]/'migrations/access_account_grant_catalog.py'
+    sys.path.insert(0,str(path.parent))
+    spec=importlib.util.spec_from_file_location('_account_access_catalog',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    import studies_migration_support as support
+    def reject(*args):raise RuntimeError('inherited_role_edge')
+    monkeypatch.setattr(support,'verify_roles',reject)
+    with pytest.raises(RuntimeError,match='inherited_role_edge'):module.verify_account_grant_catalog(None)
+
+def test_runtime_account_storage_has_explicit_scoped_read_policy():
+    source=(Path(__file__).resolve().parents[1]/'migrations/versions/0017_account_grants.py').read_text()
+    assert 'GRANT SELECT ON access.account_grants TO access_runtime' in source
+    assert 'CREATE POLICY account_grant_runtime_read' in source
+
+def test_qualifier_reserves_output_before_guard(monkeypatch,tmp_path):
+    import qualify_account_grants as q
+    output=tmp_path/'evidence.json';output.write_text('prior evidence')
+    monkeypatch.setattr(sys,'argv',['qualifier','--fixture',str(tmp_path/'missing'),'--output',str(output)])
+    monkeypatch.setattr(q,'guard',lambda:pytest.fail('guard called before output reservation'))
+    with pytest.raises(FileExistsError):q.main()
+    assert output.read_text()=='prior evidence'
+
+def test_identity24_refuses_changed_immutable_preference_source(tmp_path,monkeypatch):
+    import identity_account_grant_catalog as catalog
+    import identity_baseline
+    import shutil
+    original=catalog.HERE
+    (tmp_path/'versions').mkdir()
+    for name in ('studies-setup-reference.json','person-links-reference.json','language-preferences-reference.json'):
+        shutil.copyfile(original/name,tmp_path/name)
+    for name in ('0021_studies_account_setup.py','0022_person_links.py','0023_language_preferences.py'):
+        shutil.copyfile(original/'versions'/name,tmp_path/'versions'/name)
+    monkeypatch.setattr(catalog,'HERE',tmp_path)
+    monkeypatch.setattr(identity_baseline,'trusted_check_reader_bridge_reference',lambda:None)
+    catalog.trusted_predecessors()
+    path=tmp_path/'versions/0023_language_preferences.py';path.write_bytes(path.read_bytes()+b'\n# unexpected historical mutation\n')
+    with pytest.raises(identity_baseline.BaselineError,match='identity_account_grant_reference_unavailable'):catalog.trusted_predecessors()
+
+def test_identity_new_access_detection_uses_permission_independent_metadata():
+    source=(Path(__file__).resolve().parents[1]/'identity-migrations/identity_baseline.py').read_text()
+    assert "to_regprocedure('access.change_account_grant" not in source
+    assert "n.nspname='access' AND p.proname='change_account_grant'" in source
+
+def test_staged_identity24_foreign_projection_is_exactly_pinned():
+    import access_baseline as baseline
+    key=('identity','account_grant_target','p_account uuid')
+    assert baseline._FOREIGN_FUNCTIONS.get(key)==('identity_account_verification_owner',frozenset({'64cdb1e12e6f68238e5351358d899066d4495d0b987abfcdf940ef6ea9fa0d3b'}),'{identity_account_verification_owner=X/identity_account_verification_owner,access_command_owner=X/identity_account_verification_owner}')
+
+def test_shared_evidence_guard_branches_before_record_specific_fields():
+    import importlib.util
+    path=Path(__file__).resolve().parents[1]/'migrations/versions/0017_account_grants.py'
+    spec=importlib.util.spec_from_file_location('_account_trigger_shape',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    branch=module.EVIDENCE_BRANCH
+    assert "IF TG_TABLE_NAME='operation_outcome' THEN" in branch
+    assert "ELSIF TG_TABLE_NAME='business_event' THEN" in branch
+    assert "IF account_command THEN" in branch
+    assert "TG_TABLE_NAME='operation_outcome' AND NEW.command_type" not in branch
+
+def test_standalone_access17_rejects_runtime_set_only_role_edge():
+    import access_account_grant_catalog as catalog
+    class Result:
+        def __init__(self,value):self.value=value
+        def one_or_none(self):return self.value
+        def scalar_one(self):return self.value
+        def all(self):return self.value
+    class Connection:
+        def execute(self,statement,parameters=None):
+            sql=str(statement)
+            if 'pg_auth_members' in sql:return Result([(1,)])
+            if 'has_database_privilege' in sql:return Result(False)
+            return Result((True,False,False,False,False,False))
+    import access_baseline
+    with pytest.raises(access_baseline.BaselineError,match='access_runtime_role_unsafe'):catalog.verify_runtime_role(Connection())
+
+def test_cross_command_operation_reuse_is_an_exact_ledger_conflict():
+    import importlib.util
+    path=Path(__file__).resolve().parents[1]/'migrations/versions/0017_account_grants.py'
+    spec=importlib.util.spec_from_file_location('_account_operation_collision',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
+    command=module.SQL.split('CREATE FUNCTION access.change_account_grant(',1)[1].split('CREATE FUNCTION access.account_grant_outcome(',1)[0]
+    selection=command.split('SELECT * INTO saved FROM access.operation_outcome',1)[1].split(';',1)[0]
+    assert 'o.command_type=p_command' not in selection
+    assert 'saved.command_type IS DISTINCT FROM p_command' in command
+    assert 'operation_outcome_executor_actor_id_operation_id_key' in command
+    assert 'GET STACKED DIAGNOSTICS' in command
+
+def test_runtime_guard_preserves_exact_native_admin_only_bootstrap():
+    import access_account_grant_catalog as catalog
+    class Result:
+        def __init__(self,value):self.value=value
+        def one_or_none(self):return self.value
+        def scalar_one(self):return self.value
+        def all(self):return self.value
+    class Connection:
+        def execute(self,statement,parameters=None):
+            sql=str(statement)
+            if 'pg_auth_members' in sql:return Result([('access_runtime','postgres','supabase_admin',True,False,False)])
+            if 'has_database_privilege' in sql:return Result(False)
+            if "'postgres','supabase_admin'" in sql:return Result([('postgres',True,False,True,True,True,True,True),('supabase_admin',True,True,True,True,True,True,True)])
+            return Result((True,False,False,False,False,False))
+    catalog.verify_runtime_role(Connection())
--- a/services/access/tests/test_check_reader_bridge.py
+++ b/services/access/tests/test_check_reader_bridge.py
@@ -71,8 +71,13 @@
     with pytest.raises(b.BaselineError,match='identity_unknown_history'):
         b.verify_owned_postcondition(object(),require_head=True)
     monkeypatch.setattr(b,'verify_owned_history',lambda c:b.PREFERENCES_REVISION)
+    b.verify_owned_postcondition(object())
+    assert seen[-1]=='language_preferences'
+    with pytest.raises(b.BaselineError,match='identity_unknown_history'):
+        b.verify_owned_postcondition(object(),require_head=True)
+    monkeypatch.setattr(b,'verify_owned_history',lambda c:b.ACCOUNT_GRANT_TARGET_REVISION)
     b.verify_owned_postcondition(object(),require_head=True)
-    assert seen[-1]=='language_preferences'
+    assert seen[-1]=='account_grant_target'
 
 
 @pytest.mark.parametrize('defect', [None, 'migration', 'missing_reference', 'modified_reference', 'source_pins'])
--- /dev/null
+++ b/services/access/tests/test_deployment_package.py
@@ -0,0 +1,37 @@
+"""Own lock/source binding, isolated image inputs and fail-closed packaging."""
+from pathlib import Path
+import importlib.util
+import json
+import sys
+import pytest
+OWNER=Path(__file__).resolve().parents[1]
+
+def module():
+    path=OWNER/'deployment/package_runtime.py'
+    spec=importlib.util.spec_from_file_location('access_package',path)
+    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
+
+def test_access_image_uses_owner_frozen_bundle_and_explicit_python15():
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
+    m=module();root=tmp_path/'binding';root.mkdir();bundle=root/'runtime-bundle';bundle.mkdir()
+    for name in m.INPUTS:
+        target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('source:'+name)
+    (bundle/'payload.txt').write_text('synthetic payload')
+    manifest={'schema_version':1,'python_version':'3.15.0','uv_version':'0.13.1','inputs':{name:m.digest(root/name) for name in m.INPUTS},'files':m.inventory(bundle)}
+    (bundle/'provenance.json').write_text(json.dumps(manifest))
+    assert m.verify(root,bundle)==manifest
+    (root/'uv.lock').write_text('stale lock')
+    with pytest.raises(ValueError):m.verify(root,bundle)
+    (root/'uv.lock').write_text('source:uv.lock')
+    (bundle/'unexpected.txt').write_text('foreign payload')
+    with pytest.raises(ValueError):m.verify(root,bundle)
--- a/services/access/tests/test_grant_assign.py
+++ b/services/access/tests/test_grant_assign.py
@@ -74,7 +74,7 @@
     class Result:
         def __init__(self,sql):self.sql=str(sql)
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
-        def scalar_one(self):return 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql
+        def scalar_one(self):return 'change_account_grant' not in self.sql and 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql
     class Connection:
         def execute(self,sql):calls.append(str(sql));return Result(sql)
     monkeypatch.setattr(baseline,'verify_operator_roles',lambda c:None)
--- a/services/access/tests/test_grant_lifecycle_storage.py
+++ b/services/access/tests/test_grant_lifecycle_storage.py
@@ -45,7 +45,7 @@
     class Result:
         def __init__(self,sql):self.sql=sql
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
-        def scalar_one(self):return False if ('enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql) or 'grants_permission_scope_fkey' in self.sql else (False if 'registry_permission' in self.sql else staged) if 'pg_attribute' in self.sql else True
+        def scalar_one(self):return False if ('change_account_grant' in self.sql or 'enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql) or 'grants_permission_scope_fkey' in self.sql else (False if 'registry_permission' in self.sql else staged) if 'pg_attribute' in self.sql else True
     class Connection:
         def execute(self,sql):calls.append(str(sql));return Result(str(sql))
     monkeypatch.setattr(baseline,'verify_operator_roles',lambda c:None)
--- a/services/access/tests/test_grant_registry_bridge.py
+++ b/services/access/tests/test_grant_registry_bridge.py
@@ -43,7 +43,7 @@
         def __init__(self,sql):self.sql=sql
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
         def scalar_one(self):
-            if ('enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql):return False
+            if ('change_account_grant' in self.sql or 'enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql):return False
             if 'grants_permission_scope_fkey' in self.sql:return False
             if 'pg_attribute' in self.sql:return bridge if 'registry_permission' in self.sql else staged
             return True
--- a/services/access/tests/test_grant_revoke.py
+++ b/services/access/tests/test_grant_revoke.py
@@ -42,7 +42,7 @@
     class Result:
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
         def __init__(self,sql):self.sql=sql
-        def scalar_one(self):return 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql
+        def scalar_one(self):return 'change_account_grant' not in self.sql and 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql
     class Connection:
         def execute(self,sql):calls.append(str(sql));return Result(str(sql))
     monkeypatch.setattr(baseline,'verify_operator_roles',lambda c:None);monkeypatch.setattr(baseline,'verify_catalog',lambda c,r:selected.append(r));monkeypatch.setattr(baseline,'require_equal',lambda *args:None);monkeypatch.setattr(baseline,'rows',lambda *args:[]);monkeypatch.setattr(baseline,'acl',lambda *args:[])
--- a/services/access/tests/test_organization_application_configure.py
+++ b/services/access/tests/test_organization_application_configure.py
@@ -59,7 +59,7 @@
     class Result:
         def __init__(self,sql):self.sql=str(sql)
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
-        def scalar_one(self):return 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql and 'assign_organization_grant' not in self.sql and 'pg_attribute' not in self.sql and 'grants_permission_scope_fkey' not in self.sql
+        def scalar_one(self):return 'change_account_grant' not in self.sql and 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql and 'assign_organization_grant' not in self.sql and 'pg_attribute' not in self.sql and 'grants_permission_scope_fkey' not in self.sql
     class Connection:
         def execute(self,sql):calls.append(str(sql));return Result(sql)
     monkeypatch.setattr(baseline,'verify_operator_roles',lambda c:None)
--- a/services/access/tests/test_organization_application_storage.py
+++ b/services/access/tests/test_organization_application_storage.py
@@ -43,7 +43,7 @@
     class Result:
         def __init__(self,sql):self.sql=sql
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
-        def scalar_one(self):return 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql and 'assign_organization_grant' not in self.sql and 'configure_organization_application' not in self.sql and 'pg_attribute' not in self.sql and 'grants_permission_scope_fkey' not in self.sql
+        def scalar_one(self):return 'change_account_grant' not in self.sql and 'check_organization_permission' not in self.sql and 'enroll_studies_account' not in self.sql and 'revoke_organization_grant' not in self.sql and 'assign_organization_grant' not in self.sql and 'configure_organization_application' not in self.sql and 'pg_attribute' not in self.sql and 'grants_permission_scope_fkey' not in self.sql
     class Connection:
         def execute(self,sql):calls.append(str(sql));return Result(str(sql))
     monkeypatch.setattr(baseline,'verify_operator_roles',lambda c:None)
--- a/services/access/tests/test_strict_grant_integrity.py
+++ b/services/access/tests/test_strict_grant_integrity.py
@@ -38,7 +38,7 @@
         def __init__(self,sql):self.sql=sql
         def all(self):return [('access_command_owner','access_migrator',False,'false','true')]
         def scalar_one(self):
-            if ('enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql):return False
+            if ('change_account_grant' in self.sql or 'enroll_studies_account' in self.sql or 'check_organization_permission' in self.sql or 'revoke_organization_grant' in self.sql or 'assign_organization_grant' in self.sql):return False
             if 'grants_permission_scope_fkey' in self.sql:return strict
             if 'pg_attribute' in self.sql:return bridge if 'registry_permission' in self.sql else True
             return True
--- /dev/null
+++ b/apps/leave/docs/testing/e1-access-configuration-evidence.md
@@ -0,0 +1,95 @@
+# E1-ACCESS-A: controlled account grants
+
+2026-10-26. [Execution spec](../../../../_bmad-output/implementation-artifacts/spec-1-6-e1-access-a-account-grant-configuration.md).
+[Source-bound receipt](evidence/e1-access-configuration-20261026.json) records exact source,
+reference, tool-input and retained proof/log hashes. Implementation verified; independent
+review is pending. Effective runtime decisions remain ACCESS-B; PtS cutover remains PTS-ADOPT.
+
+Existing registry and organization provisioning are credited and preserved. Identity24
+adds a private selected-account projection; Access17 adds separate retained account grants,
+closed typed operator commands, exact revision checks, current original-login authority,
+server actor/UTC attribution and atomic outcomes/events. No person, employment or organization
+membership is needed for an account grant. A disabled application may be configured.
+
+| Acceptance | Actual verification |
+| --- | --- |
+| Closed input, typed receipt, exact command/app/account authority | Focused failing-first tests; final owner/release suite **2,021 passed in100.02s**, one existing Starlette/httpx deprecation warning. Actual original Access operator login and CLI worker execute/recover a committed revoke. Changed input and cross-command operation reuse conflict. |
+| Retry, revision and concurrency | Native qualifier passes12 stages: creation/exact retry, stale/absence conflicts, unchanged without event, concurrent exact-revision revoke, retained-ID regrant, delayed revoke, selected lookup, same-person independent accounts and inactive-account refusal. Supplemental concurrent absence claims retain one mapping and no losing outcome/event; identical operation retries return one receipt/event. |
+| Evidence and structural safety | Actual missing-event injection rolls back both creation and revocation; exact operations succeed after explicit trigger restoration. Both account/organization permission FK directions reject23503 through alternate owner writes. Actual runtime cannot DDL/write; forced RLS reads only its asserted account and clears transaction context on commit/rollback/reuse. |
+| Short bounded observation and current authority | Exact wrong-account authority denies before a blocked Identity projection. An actual local advisory-lock wait exceeding five seconds rejects the stale observation before mutation; exact retry succeeds. After Auth/profile deactivation, exact revoke succeeds and reassignment fails. Revoked exact authority denies execute and lookup with unchanged grants/outcomes/events. |
+| Controlled clean, previous and failure/recovery | Independent always-rollback reference rehearsal restores exact predecessor catalog before publication. Final source bootstraps genuinely empty owner schemas and upgrades two populated prior16/23 fixtures. Both owner catalogs pass under their real migration logins across five final frames. Actual release coordinator blocks its dry activation callback on catalog failure, leaves Access16 intact, and permits the boundary after explicit reconciliation/forward retry. |
+| Previous organization clients and retained rows | Captured previous adapters replay/recover all26 original operations. Old enable/disable and membership retirement/rejoin commands work; a retained grant rebinds explicitly at revision2→3. Delayed old revoke replay and a fresh stale old-membership revoke preserve the new binding. Both actual old grant IDs, creator strings/actors and creation timestamps match preupgrade committed receipts. |
+| Explicit synthetic legacy adoption | A selected legacy11 PtS row produces one ordinary account command under the actual current executor. All four legacy source rows retain composite IDs, creator strings and timestamps. Unselected rows are not converted; unknown permission and missing actor mappings refuse preparation. The source stays at11. No automatic union/import or consumer activation. |
+| Frozen production image | Access installs its own frozen production lock offline with selected Python3.15.0/uv0.13.1, replacing the PtS requirements dependency. Actual image starts as UID65532 with read-only root, no capabilities/network/migration configuration and health200. Stale-lock and foreign-payload builds fail. Image/container are normally stopped and retained. |
+
+Historical Access migrations/references1–16 and Identity1–23 remain byte-identical to
+the pre-story capture. Native source-copy tampering and an unexpected SET-only runtime
+role edge are rejected. The new runtime guard preserves only the independently observed
+Supabase ADMIN-only bootstrap edge, with its exact flags, grantor and bootstrap role attributes.
+
+## Commands and custody
+
+Prepared interpreter `P` is
+`platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`.
+Private frame `.local/leave-access-a-20261026/` contains guarded fixture-only drivers,
+credentials and fsynced operation journals; do not publish its private inputs.
+
+```sh
+PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$P" -I -B -m pytest services/access/tests apps/pts/tests/test_release.py -q -p no:cacheprovider
+"$P" -I -B services/access/tests/qualify_account_grants.py --fixture .local/leave-access-a-20261026/account2-fixture-private.json --output .local/leave-access-a-20261026/account-native-02.json
+python3 tools/py/run_compose_supabase.py --check-only
+python3 tools/py/run_compose_supabase.py --identity-authority owned --no-seeds --check-only
+"$P" -I -B -c 'import sys;sys.path.insert(0,"services/access");sys.argv=["export_openapi.py","--check"];import export_openapi;raise SystemExit(export_openapi.main())'
+"$P" -I -B services/access/deployment/verify_runtime.py --root services/access --bundle services/access/runtime-bundle
+```
+
+Both composers, unchanged HTTP OpenAPI and current bundle checks pass. This story adds
+operator contracts, not an HTTP administration endpoint; generated API types stay current.
+The actual image proof is health/packaging evidence, not database/Auth integration or
+runtime account-admission evidence. The release activation callback is a recorded dry
+boundary; no service or consumer cutover occurs.
+
+Private root drivers: `prepare_previous.py`, `resume_previous.py`, `prepare_cohorts.py`,
+`rehearse_identity24.py`, `rehearse_access17_02.py`, `upgrade.py`,
+`prepare_replacement_frames.py`, `prepare_cohorts2.py`, `prepare_account_fixture2.py`,
+`supplement_native.py`, `supplement_authority.py`, `prove_legacy_cohort.py`,
+`prove_previous_clients_continue03.py`, `prove_release_failure.py`, `prepare_clean2.py`,
+`prove_final_catalogs.py`, `prove_image.py`. They bind actual container/network/loopback
+and explicit `aca_88a737ddad7b_<namespace>` scratch databases on Leave55582; no shared KDG
+connection or credential rotation. Reuse requires fresh reviewed fixture/output paths,
+not resetting or blindly rerunning accepted commands. Normal stack stop preserves volumes.
+
+## Retained failures and corrections
+
+Initial parser/package tests fail before implementation. Native rehearsals found a
+permission-dependent cross-owner metadata probe, missing strict projection allowlist,
+PL/pgSQL CASE syntax and shared-trigger record-field access. All were corrected and
+rehearsed independently. The first accepted candidate reference and all installed frames
+are preserved; corrected Access17 uses fresh reference/native/populated/clean frames.
+The first failed account operation is reconciled with no grant/outcome/event.
+
+A rollback-only role probe exposed missing standalone runtime membership validation;
+the first stricter guard then correctly failed on the existing native bootstrap edge.
+Its exact independently read ADMIN-only metadata is now preserved; unexpected outgoing
+SET-only membership still fails. Cross-command operation collisions now produce the
+specific safe conflict using the exact ledger uniqueness constraint, preserving other errors.
+
+Driver corrections are retained: prior source16 initially required its declared reader
+SET-only prerequisite; it was explicitly prepared before retry. A supplemental admin
+attempt to update protected authority denied42501; the actual owner completed the proof.
+Previous-client proof initially selected a retired replay receipt instead of the new join,
+and incorrectly expected an absent/new grant rather than its historical retained revision.
+The corrected continuation recovers the explicit committed operation; no source semantics
+were changed. Initial unscoped owner row snapshots returned empty through RLS and do not
+establish data preservation; final guarded reads compare actual rows to preupgrade receipts.
+Isolated Python's direct exporter lacks its import path; the explicit owner-path launch passes.
+
+## Impact decisions
+
+- Scaffold: proven controlled migration, original-login operator and offline packaging
+  patterns reused owner locally; no new generic importer/runtime authorization framework.
+- Shared UI: none; no UI surface is introduced.
+- Agent context: existing ownership, scope, attribution and release rules suffice.
+- Documentation: owner account-grant runbook, this evidence and Leave tracker/handoff.
+- ADR: implements accepted scope, attribution, structural integrity and release decisions;
+  no accepted ADR is modified and no new decision is needed.

`. Read that file — it is the content under review.

Do not invoke any skill, and do not spawn subagents of your own — you are the reviewer. If the instruction file is unreadable, report that exact failure and stop. Return your findings as text in your final message; do not route them through any findings-reporting tool the host may offer.
