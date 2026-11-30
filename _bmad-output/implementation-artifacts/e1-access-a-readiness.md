# Access A readiness — 2026-11-15

**Completion update — 2026-11-16:** the user approved and continued the extraction-only
spec at checkpoint1. Implementation, consuming/package checks and all three BMAD
reviews are complete; see the execution spec's receipts and limitations. The
evidence frame `.local/e1-access-a/20261116T044803Z/` preserves approved intent,
immediate preimages and source/index custody. A new-item usage marker covers this
implementation segment without resetting opening/D2-B starts. The planning assessment
below is retained provenance; B/C and People Q1/Q2 remain proposed.

**Historical planning state below; superseded by the completion update above.**
[Execution spec](spec-access-neutral-helper-extraction.md) implements
only Slice A of [the proposed canonical contract](../../platform/docs/architecture/contracts/access-pooling-and-own-decisions.md).
The [parent proposal](spec-shared-work-profiles-and-access-performance.md) remains draft;
its frozen intent and People Q1/Q2 are unchanged. B and C are separate later decisions.

## Evidence and decision

Frame: `.local/e1-access-readiness/20261115T184531Z/`. Read `performance-reconciliation.md`,
`continuation-segment.json` and `factory-configuration.json`. November9 diagnosis is
complete and contains connection/query/hop/runner evidence. November15 probes failed
under observed contention. Original incident cause remains unknown. No new load,
fixture write, runtime extraction or qualification occurred in this readiness segment.

A is independently reviewable and testable; it supplies a neutral owner boundary,
not a latency correction. The important uncovered refactoring risk is the concrete
dedicated adapter/timer behavior. Characterize before moving it. Existing provider,
SQLSTATE and HTTP timeout tests are useful but do not establish real rollback.

## BMAD planning assessment

- Intent gaps: none for extraction-only A. Do not answer or remove shared-work Q1/Q2.
- Irreversibles: none authorized; synthetic native proof writes need a separately
  bounded source-bound plan. No migration, production or external mutation belongs here.
- Footprint: three new Access owner modules, mapped imports, tests and active
  package/readiness/fixture assembly; no new consumer API or dependency.
- Readiness: paths/actions and Given/When/Then witnesses are concrete. Remaining gate
  is the new spec's checkpoint approval, not inferred approval of the parent proposal.
- Verification gaps: characterization RED/GREEN, affected HTTP/source tests, actual
  restricted-role recovery/consuming proof and formal reviews have not run for A.

## Requirement-to-test map

Active import consumers are
`services/access/{main,capability_check,identity_context,discovery,discovery_query,organization_entry,people_setup,identity_preferences,studies_access}.py`.
Update `services/access/deployment/{verify_runtime.py,package_runtime.py,Dockerfile.dockerignore}`
and `services/access/studies_readiness.py` runtime/source inventories. Active verification
imports additionally occur in `services/access/tests/test_studies_current_qualification.py`
and `qualify_{language_preferences,studies_enrollment,studies_current}.py`.
Reconcile `apps/scribeswell/tests/{studies_owner_fixture,studies_frozen_runtime_fixture}.py`
active runtime membership, preserving frozen release identities. Keep
`services/access/{current_session_native,file_cleanup_native}.py` outside extraction.
The five-file overlay in
`platform/builder-cli/scripts/leave_draft_editor_reuse_fixture.py` cannot automatically
reconstruct an equivalent baseline after the module graph changes. Preserve historical
preimages and hashes; reconcile new consuming assembly explicitly before executing it.

The retained Access interpreter currently links to selected Python3.15 under
`platform/deployment/.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/python/bin/python3.15`.
This is a filesystem observation, not a fresh execution/qualification of that binary.

| Requirement | Existing or required witness |
| --- | --- |
| Provider eligibility/errors/fresh requests | `test_studies_identity.py`, `test_capability_check.py`, `test_discovery.py` |
| Adapter deadlines/cleanup/caller cancellation | Extend `test_studies_identity.py` with actual adapter/injected Psycopg plumbing before extraction; preserve existing capability timeout tests |
| Caller/scope/current decisions | `test_organization_entry.py`, `test_people_setup_references.py`, `test_language_preferences.py`, `test_studies_access.py`, `test_organization_check.py` |
| Safe source custody/packaging | `test_studies_readiness.py`, `test_deployment_package.py`, `test_capability_qualification.py`, `test_studies_current_qualification.py`; active Scribeswell assembly |
| Wire unchanged | Owning `export_openapi.py --check`; regenerate only through exporter if a real discrepancy needs investigation |
| Actual roles/revocation/recovery | Existing `qualify_capabilities.py`, `qualify_discovery.py`, `qualify_studies_current.py` against source-bound synthetic fixtures, then maintained/fresh Leave consuming proof |

After the spec's focused command, affected checks use:

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 services/access/.venv/bin/python -I -B -m pytest -p no:cacheprovider services/access/tests/test_discovery.py services/access/tests/test_organization_entry.py services/access/tests/test_people_setup_references.py services/access/tests/test_language_preferences.py services/access/tests/test_studies_access.py services/access/tests/test_organization_check.py services/access/tests/test_studies_readiness.py services/access/tests/test_deployment_package.py services/access/tests/test_capability_qualification.py services/access/tests/test_studies_current_qualification.py -q
services/access/.venv/bin/python -B services/access/export_openapi.py --check
```

Check selected interpreter/retained dependencies, package manifests and fixture guards
before execution; do not sync using shell-default uv. These commands are not recorded
as test results. Do not recreate completed toolchain qualification for freshness.

New modules change source identities and invalidate old readiness artifacts by design.
The old five-file Leave baseline overlay needs explicit new-module reconciliation;
never silently treat it as an equivalent counterfactual. Retain completed frozen source,
release pins and raw nonpasses. Before any new application experiment declare its
question, evidence gap, fixed source/host/workload conditions, bounds, stop and decision.
Do not obtain approval by launching a speculative workload.

## Leave effect and next action

Opening implementation/review stays complete; current both-scale qualification is
open. Browser/runner/service/DB intervals remain distinct and overlapping; subtract no
observation overhead from acceptance. November15 synthetic writes mean historical
105445 counts are not current observations. Preserve all retained failed/borrowed data.
D3/D4/D5 and hosted/full E1 do not advance from this planning result.

Next after actual A approval: re-read the spec and sources, set ready-for-dev through
the retained BMAD checkpoint, record a permitted new-item usage start without resetting
opening/D2-B markers, then characterize before extraction. Continue D00 collection.
