---
title: 'Leave E1 hosted Leave-only migration qualification'
type: 'chore'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0020-safe-schema-changes-and-release-recovery.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Qualify the protected Leave-only migration job for the published
`0006_draft_input_version` candidate. Use the original restricted Leave
migrator, PostgreSQL managed role semantics, exact packaged entrypoint and
UID/GID 65532 evidence custody. Require an exact successful private report
and independent original-login readback before treating the run as
complete. Prove that a wrong role, bad report, failed job or unexpected
predecessor blocks the next step. Preserve the People prerequisite.
This increment uses a bounded local synthetic fixture. The production
runner binding, full cutover and recovery use the existing activation gates.

</frozen-after-approval>

## Implementation Notes

This is a localized qualification increment with reversible local
resources, no product intent gaps and no production authority. A clean
isolated source reference uses `023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c`
to preserve concurrent work. New private sources and exact receipts are
under `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-migration-qualification-20261127/`.
Reuse the pinned managed pair for container isolation and the packaged
migration fixture's report custody. An independent Leave reader must
inspect the original password-authenticated role and use its existing
transaction-local `SET ROLE leave_owner` to verify the owner ledger.
The predecessor hosted preparer and generated migration code retain
their established scope.

Changed-file scope for this increment. The files are in the
private qualification directory above.

- `leave_migration_job.py` implements restricted TLS preflight, original
  package execution, private report readback and terminal-plus-ledger
  confirmation.
- `test_leave_job.py` exercises exact report and terminal acceptance and
  filesystem custody refusal with isolated directories.
- `qualify_leave_job.py` runs the packaged entrypoint against managed
  PostgreSQL with certificate-checked loopback TLS and verifies the
  separate report and ledger after a real job failure and a fresh
  successful attempt. The source and cached image closure is bound to
  a one-use local qualification packet.
- `verify_leave_fixture_custody.py` independently checks disposable
  assets and removes only the nonce-owned resources from the resolved
  first setup failure.

The first native run stopped at directory setup. The initializer
applied mode 0700 after transferring ownership without CAP_FOWNER.
Applying the mode before transferring ownership fixed that stop. A
fresh packet then qualified the native job. Review found three gaps,
and the final corrected packet `6a2db8e672ed305fbb13a92776fbacf9`
passed on the exact cached images with a fresh fixture.

Run `python3 -B <qualification-directory>/test_leave_job.py` for the
five focused controls. The matching one-use invocation, private
report observations and pre-cleanup terminal snapshot are bound by the
independent qualification receipt. The failure arm had a nonzero
exit and no Leave ledger. The successful arm verified the exact report
and head, and a separate read confirmed People stayed at
`0002_employment`. Eight containers and two volumes from the final
fixture were independently absent.
[Qualification and disposal](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/hosted-leave-migration-qualification-20261127/qualification-completion.json).

The tested job and private report support the hosted coordinator work.
The production release lock, durable pending marker, exact hosted
credential and report bindings, eight-service activation and current-data
recovery still need their own qualification. A fixture-only check
confirmed revocation of the temporary Leave command-owner CREATE grant.
Account for that grant in the controlled hosted owner phase. Scaffold,
shared UI, agent context and ADRs continue to use existing contracts.

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| A pre-existing collation could pass the empty-schema gate. | High, repaired. The dependency check classifies the schema as drift and a real PostgreSQL collation control refused dispatch. |
| A replacement People receipt could present the expected ledger despite an unsuccessful terminal result. | Medium, repaired. The binding verifies the pinned receipt and requires the successful status, terminal exit, reconciled preimage and clear pending list. |
| Cleanup could remove terminal source evidence before writing the result. | Medium, repaired. The packet writes and syncs the terminal, job and report evidence before cleanup. The final receipt binds that snapshot and preserves an explicit cleanup-unconfirmed outcome if disposal fails. |
