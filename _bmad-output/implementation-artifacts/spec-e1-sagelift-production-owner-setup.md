---
title: 'Prepare scoped Sagelift Leave access in production'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context: ['AGENTS.md']
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Prepare the verified Sagelift account and its scoped Leave permissions in production while Leave remains globally disabled. Reuse the existing protected owner credentials and the owner command boundary already used for production KDG. The user's approval covers pilot staging and later gated rollout.

## Boundaries & Constraints

Use the verified Sagelift work account and Sagelift organization only. Preserve existing accounts, enrollment, Liseli Foundation and the personal denial case. The owner executes existing typed commands. An original migrator may only prepare and retire that owner's exact operator authority. Keep commands, roles and credentials scoped and secrets on the host. Never rotate credentials, assume another database role, write business tables directly, globally enable Leave or mutate the running host configuration. Record one operation with bounded interruption reconciliation. Keep raw identities and credentials out of progress output.

## I/O & Edge-Case Matrix

| Input | Expected behavior |
| --- | --- |
| Exact bound pilot and clean initial production rows | Verify original logins first. Prepare the scoped pilot rows and verify every command and authority retirement. |
| Wrong target, unexpected preimage or scoped/broad competing authority | Refuse before changing the affected scope. |
| Lost reply, operation failure or partial command set | Preserve exact owner receipts and distinguish the settled prefix from uncertain work. Retire only this operation's authority when safe. No blind replay. |

</frozen-after-approval>

## Code Map

- Store operation-only files under `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`. Use `pilot-onboarding-20261126/remaining-pilot-20261126/owner-command-draft-manifest.json`, `owner-command-drafts/`, and `sagelift-owner-inputs.private.json`. SHA-bind the two exact Identity drafts for actor and Sagelift non-owner membership and the four exact disabled registry drafts. Exclude the Liseli membership draft. For Sagelift only, derive exact organization configuration and two grants from the current relational preimage and actual membership receipt, using `organization_application.configure` and `grant.assign` with own read/manage and direct read entry. Qualified shapes in `.local/e1-a1-activation-tooling/20261106T080344Z/owner-transport/owner_transport.py`, `services/access/{GRANT-ASSIGN,ORGANIZATION-APPLICATION-CONFIGURE}.md` and typed parsers. Can stage org and grants behind disabled global app.
- Reuse `.local/kdg-production-rehearsal/register-kdg-host.py`, `register-kdg-worker.py`, and `register-kdg-capabilities-worker.py` for original production roles, pinned CA, local exact retained Access image, protected source, no-pull restricted carrier and per-scope transactions. On boabab, `approved-execution-01/inputs/{identity,access}-connection.json` and `owner-phases.env` in the original owner custody passed safe schema checks. Read through protected no-follow opens. Use original TLS verify-full login and verify current role/head plus narrow privileges. Verify installed owner adapter source hashes before execution. Execute by `identity_operator` or `access_operator` and read its typed outcome while exact authority remains enabled.
- Authority keys are Identity account target, then precise Sagelift org/account membership; Access app-only platform scopes for registration, permission and entry, then exact organization/app with account only for grants. Share a scope only across its exact approved commands. Use existing owner revisioned retirement and actor attribution. Record operation/command/authority identities durably and safe receipts before retiring. Confirm business preimages/results through owner readback, independent of the returned apply result. Recover matching existing rows and preserve any unsettled markers as required by the existing host journal patterns.

## Tasks & Acceptance

- [ ] `stage-sagelift-owner-host.py` and `stage-sagelift-owner-worker.py` bind the approved packet, original credentials and four restricted logins. Provide read-only check, scoped staging and operation-bound readback using existing lock/custody. Readback distinguishes exact completed state from partial progress.
- [ ] `test_stage_sagelift_owner.py` observes the missing boundary first and covers the matrix, exact draft selection, operation identities and command ordering, independently correlated receipts and sanitized failure output.
- Given the verified Sagelift account, when staging finishes, then current Sagelift non-owner membership and exact own read/manage grants exist under a globally disabled Leave registration, temporary authority is retired, and effects concern only the approved pilot target and required registry definitions.

## Implementation Notes

Standing staging and release approval recorded. Clean candidate checkout is the source baseline. No runtime image, app UI, scaffold or accepted ADR changes. The coordinator runs the reviewed hosted preflight and authorized apply after local review. A protected missing or conflicting preimage is a real refusal.

## Spec Change Log

## Review Triage Log

| Finding | Verdict and route | Evidence |
| --- | --- | --- |
| Claim publication interruption | High, patch | A failed claim write left an occupied directory that every mode refused. Build and sync the complete sibling before publication. |
| Local path in transported script | High, patch | Python defines `<stdin>` as a filename in a shallow host working directory. Local-only path resolution now happens in local mode. |
| Exact packet not bound across check and apply | High, patch | Both modes could independently load changed source. Apply and reconciliation now take the verified digest. |
| Carrier cache and mount qualification | Medium, patch | Current production independently reported both image identities equal. Tests now exercise their separate checks, no pull and read-only journal. |
| Late migrator commit | High, patch | The missing authority could still commit after a stale reconciliation closed its scope. Independently settle the original runner and serialize the read. |
| Retirement after external drift | High, patch | Current business drift could block safe retirement of an exact unused authority. Validate authority ownership separately while withholding completion. |
| Future grant command collision | High, patch | Check deterministic IDs before any of the earlier effects can commit. |
| Corrupt journal summary | Medium, patch | Invalid collection fields could break refusal formatting. Return closed diagnostic status. |
| Real persisted receipt evidence | High, patch | Store-level checks now reject a mismatched independent fingerprint or event. |
| Global Leave enabled drift | High, patch | Store-level readback requires Leave remain disabled in the complete staging observation. |

## Verification

Run the targeted `python3 -B -m unittest discover -s <cutover-dir> -p test_stage_sagelift_owner.py`, then full cutover tests. Reconcile actual original-login read-only check and production independent proof before updating pilot readiness.

The repaired suite passed 25 focused cases after three independent reviews.
The first production check refused a mistyped Access parser fingerprint
before mutation. Exact bytes in the production archive and corresponding
qualified source matched. Corrected the pinned copy and bound a fresh
operation before the next check.

The corrected production run independently verified all four original
operator and migrator logins, completed all nine exact Sagelift commands,
and verified their effects again in a separate readback. Seven temporary
authority scopes were retired. The readback proved the global Leave
registration remained disabled and found no uncertain command or active
temporary authority. Liseli Foundation and the existing personal account
were outside the operation's scope.
[Independent production owner readback](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/sagelift-owner-readback-418b1b72-bcd2-4798-a224-4db1ab6567a2.json).
