# E1-ENV execution evidence

## Current result — 2026-10-26

**Implemented and verified; internal review completed.** Earlier execution snapshots
below are historical. This proves E1-ENV's base environment, not the Leave journey.
The [nonsecret machine record](evidence/e1-env-foundation-20261026.json) retains exact
image identities, source hashes, successful native commands and qualification limits.

The user approved shared development and isolated destructive acceptance. Retained
KDG run `99b7231c-0a5b-4bdb-98e8-3329564c526a` passed protected marker inspection,
normal up and verify with pinned Supabase2.120.0. Auth55481/PostgreSQL55482 remain
running for shared development. No KDG reset, reseed, application migration, account
mutation or grant was performed. The unrelated root Supabase project is not adopted.

`platform/deployment/environments/leave-local.json` is acceptance-only. Successful
run `88a737dd-ad7b-429a-a83c-5d103716d659`, project
`agri-leave-iKc33a17QpqoPF0QNxbWWQ`, uses Auth55581/PostgreSQL55582 and the explicit
localhost-bound subnet10.254.26.0/24. One acceptance instance fits these fixed ports/
subnet. Repeat smoke on the same run; before a fresh run, remove only the previous
run's verified unused network after normal stop. Retain volumes, failures and evidence;
never prune or remove KDG/historical resources. Hosted/parallel CI is not qualified.

### Acceptance traceability

| E1-ENV criterion | Actual evidence |
| --- | --- |
| Pinned explicit foundation and commands | Real prepare/up/verify on acceptance; shared KDG up/verify; selected versions and images below |
| Foreign-target/reuse refusal | Closed schema, private marker/config/symlink/unknown-run tests; fixture refuses KDG and production inputs |
| Owner setup and restricted runtime | Explicit supabase_admin bootstrap only provisions roles/schema; owner login applies fixture; runtime CREATE TABLE and SET ROLE owner denied with SQLSTATE42501 |
| Failure blocks dependent work | Real failed setup retained its attempt marker; retry returned fixture_already_attempted and smoke fixture_not_ready; no automatic repair/reversal |
| Synthetic Auth and organization isolation | Two real password logins, persisted nonprofit/for_profit rows, each runtime sees its own org only; wrong passwords rejected; all three roles are nonsuperuser/nocreatedb/nocreaterole/nobypassrls |
| Incremental later consumers | Environment-only fixture imports no application server; generated-reference, People, Leave, browser and Entra keep their own gates |

Successful sequence: prepare → up → setup → smoke → verify → stop → up → smoke →
stop. Both smoke runs passed without reseeding. Direct public signup returned422/
error_code=signup_disabled. Only disposable Leave enables the email provider; global,
anonymous and SMS signup stay disabled. KDG generated config is byte-identical.
Final acceptance stack is normally stopped with verified data retained.

Permission probes catch only PostgreSQL42501 inside valid statements, so arbitrary
connection/syntax failures cannot count as denial. Password rejection diagnostics
are bounded/private and fail closed. Credentials remain in memory or the run's private
0600 ready file. Synthetic per-org SQL logins are test identities, not a production
authorization or credential pattern.

### Commands and compatibility

Use `python3 platform/deployment/dev.py prepare|up|verify|stop --target
platform/deployment/environments/leave-local.json --run-id <canonical-UUID> --supabase
<absolute-pinned-CLI>`. Setup/smoke use `python3 platform/deployment/leave_foundation.py
setup|smoke` with the same arguments. Use the existing KDG target/run for shared
development up/verify; do not reset or seed it. Leave web/API/callback integration is
later consuming-story work. Nothing here starts a Leave application.

For a fresh acceptance UUID after stopping the previous run, the following guarded
procedure removes only that stopped instance's unused network. Set `ENV_RUN` to the
explicit prior acceptance UUID; it never removes a volume or invokes a database reset.
It deliberately refuses a shared KDG target. Repeat startup of the same UUID can also
recreate its owned network without discarding the retained fixture.

```sh
python3 - "$ENV_RUN" <<'PY'
import sys, uuid
sys.path.insert(0, 'platform/deployment')
import dev, native_cli
run_id = sys.argv[1]
if str(uuid.UUID(run_id)) != run_id:
    raise SystemExit('Canonical acceptance UUID required')
raw = dev.read(dev.ROOT / 'platform/deployment/environments/leave-local.json')
target = dev.decode(raw)
native_cli.validate_target(target)
if target['target_id'] != 'leave-local':
    raise SystemExit('Acceptance target required')
path = native_cli.run_path(target, run_id)
native_cli.check_run(path, target, raw, run_id)
network = native_cli.network(target, run_id, False, path)
if native_cli.docker(['ps', '-aq', '--filter', 'network=' + network], path).strip():
    raise SystemExit('Stop this acceptance instance before network removal')
native_cli.docker(['network', 'rm', network], path)
print('Removed only the verified unused acceptance network; volumes retained.')
PY
```

Selected retained tools: Node26.11.1/npm12.2.0/Python3.15.0/Supabase CLI2.120.0;
existing baseline owns uv0.13.1 and the wider library set. Final affected tests pass
on Python3.15; initial stdlib lifecycle probes also used system Python3.12.3.
Actual PostgreSQL17.11 image postgres:17.11.0.004, AuthGoTruev2.197.0, Kong2.8.1.
Extensions: pg_stat_statements1.11, pgcrypto1.3, plpgsql1.0, supabase_vault0.3.1,
uuid-ossp1.1. Exact image IDs and selected metadata/source hashes are retained in
`.local/leave-env-20261026/runtime-identities-v5.json`.

PtS now uses the root npm workspace/lock. Its ranges/source remain; its TypeScript5.9.3
is nested while root7.0.2 remains. Resolution added exactly three entries (PtS workspace,
link and compiler), removed none and changed no existing package entry. Root lock SHA256:
`d582e3e82cab94dcee48c9237a2a8d9a156eb916f443a3e04b7412448e7eb9f7`.
The redundant PtS lock was retired after clean install, both app builds and54 PtS
browser tests passed; original bytes remain in the before snapshot. Workspace installs
are batched once; generic prefix support remains. CI selects exact Node/npm and
workspace browser commands. Publication, base paths, admission and Python owners stay
unchanged. No checkout node_modules installation was performed.

### Exact verification and limits

- Initially failing acceptance was observed for missing target support/subnet,
  overlong identity, wrong bootstrap identity, generic-failure denial proof, disabled
  email provider, installer/CI batching and shared-port test interference.
- `PYTHONPATH=platform/deployment:platform/deployment/tests <selected-python3.15> -m unittest -q test_native_cli test_leave_foundation test_dev test_docker_gate test_install test_production_workflow` —91 passed,11.287s after review fixes (earlier83 passed,19.573s). Copied legacy fixtures allocate temporary IPv4/IPv6 ports without changing real targets.
- `node --test platform/deployment/tests/*.test.mjs` —13 passed. Release manifest validation and composition check-only passed; no composed SQL applied.
- Isolated `npm ci --ignore-scripts` —529 packages. Registry/integrity validation and PtS/Scribeswell builds/type checks passed; existing chunk warnings remain.
- `npm run test:browser --workspace=apps/pts/web` —54 passed. Its old Sources recovery assertion expected text already removed by the catalogue UI. The corrected assertion checks the semantic Source catalogue region and preserves all return-URL checks; product behavior is unchanged.
- Bounded Scribeswell tabs/reader/launcher/privacy regression —30 passed. The isolated callback check passed under both original/adopted locks (two each); the broad-run failure was not reproduced.
- Full Scribeswell suite —**not qualified**:1,012 cases exceeded the600s harness deadline and reported failures. The frontend-only copy also lacked backend modules used by newer parity tests. No full-app/device/Entra pass is claimed. Its leftover Vite listener was explicitly stopped after checking capsule ownership.

Native receipts/output remain in `.local/leave-env-20261026`; generated lock and
clean-install/build/browser/original-lock receipts remain in
`platform/deployment/.local/leave-workspace-adoption-20261026`. Earlier failures and
mixed-source results remain preserved, not reclassified as passes.

### Review closeout

Three independent reviewers completed the build review. All actionable findings were
patched and verified; the duplicate port-allocation finding was grouped. A streaming
output collector was rejected as disproportionate for the closed, bounded fixture
commands; the existing private output handling and size check remain documented.

Reviewed smoke passed twice against the retained real fixture. It now repeats typed
public-signup and wrong-Auth-password rejection, checks current restricted-role flags,
and proves INSERT/UPDATE/DELETE denial alongside DDL and owner-role denial. Negative
unit cases cover missing/wrong identity, tokens and organization rows. A deliberately
widened synthetic INSERT grant caused the denial probe to fail; the grant was revoked
in finally, both organization rows remained unchanged, and complete smoke passed again.
Server settings were observed as lock3s, statement8s, transaction20s and idle5s. A
rollback-only long transaction with its statement deadline disabled was terminated by
PostgreSQL after20.147s, before the host30s command timeout.

The actual production installer also ran in a separate isolated source copy with its
ordinary npm-ci policy, followed by both app builds/type checks. npm12's default policy
blocked the unapproved esbuild lifecycle script; no additional script was approved.
This qualifies the actual installer command under the pinned npm policy. Initial
browser retries inside the sandbox could not open their web-server ports; those are
failed environment attempts, not product failures. The normal-install capsule passed
all54 PtS cases. Scribeswell initially had29 passes/one keyboard setup timeout; that
scenario then passed both device cases alone and the complete scoped30-case run
passed again. The timeout's cause remains unverified. An attempted original-lock
comparison could not start because the scoped run held its port; no baseline result
is claimed for that attempt. All command receipts/log digests remain retained.

Original source hashes and earlier receipts are historical; the machine record's
review_followup phase binds the patched sources and new checks separately. A resource
comparison preserved every original container/volume ID, but one original network ID
was absent; its removal cause was not observed amid concurrent work. No blanket claim
that every original network remained is made.

### Recovery and impact decisions

Default Docker pools were exhausted; the acceptance-only subnet preserves historical
networks. Vendor truncation of the initial41-character project also made its first
full-name stop miss containers. Root verified the owned network, stopped only the
observed truncated test project and removed only its unused acceptance network. The
shortened prefix retains the whole UUID. Later corrected stop/restart passed normally.
Failed volumes/synthetic accounts remain. Explicit supabase_admin bootstrap fixes
postgres's42501 schema-ownership failure; schema setup/runtime remain restricted.

Scaffold: extend existing native/configuration/test and manifest-installer owners;
no competing orchestrator. Shared UI: none. Agent context: existing safeguards suffice.
Documentation: evidence, environment contract, handoff, owner guides and tracker.
ADR: existing accepted decisions unchanged; topology refinement lives in the mutable
contract. No commit, production/deployment/migration, real grant, customer email/data
operation or external provider change. Whole-epic/generator/browser/provider acceptance
remains in the approved dependency order.

## Historical execution snapshot

2026-10-26. **Status: in progress; no runtime foundation acceptance claimed.**
Authoritative criteria remain E1-ENV in the approved epics and the existing environment
contract. Planning approval and existing shared-owner evidence are not Leave delivery.

## Implemented candidate

The existing thin native Supabase CLI route now supports a closed Leave disposable
target, separate ports/namespace and a bounded environment-only setup/smoke fixture.
The fixture provisions synthetic local Auth accounts and a dedicated two-organization
SQL schema with distinct setup/runtime logins. Its smoke command checks real password
sign-in, organization row isolation, wrong-password denial, runtime DDL denial and
owner-role escalation denial. These runtime checks have not yet executed successfully.

The implementation agent observed Leave-target acceptance fail with `schema_mismatch`
before implementation, then pass. Focused native/foundation verification after the
subnet correction passed 27 tests in 71.984 seconds. Parent verification is retained
under `.local/leave-env-20261026`; an earlier parent run overlapped the subnet edits
and failed with mixed-source schema/subnet expectations. Its result is preserved;
Stable-source parent verification subsequently passed all 65 tests in 14.688 seconds:
`PYTHONPATH=platform/deployment:platform/deployment/tests python3 -m unittest -v test_native_cli test_leave_foundation test_dev test_docker_gate`.
Receipt: `.local/leave-env-20261026/tests-110131629975.json`; stdout/stderr are retained
alongside it. Leave sprint validation and scoped `git diff --check` also passed.

## Actual startup findings

Fresh Leave preparation succeeded for run `fecc1ff1-716a-47f8-b732-bb155bc10f3b`.
Startup did not reach Supabase service creation. Initial sandbox Docker access was
denied; permitted tracing subsequently isolated failure at Docker network creation.
The daemon reported `all predefined address pools have been fully subnetted`.
There was no observed port conflict. Existing networks were neither removed nor pruned.

Docker/host route inspection showed no 10.x subnet. A candidate explicit Leave test
subnet `10.254.26.0/24` was added with creation and IPAM-inspection tests. The original
prepared run is retained and no longer matches the changed target; it must not be
silently adopted. A fixed test subnet supports one retained network at a time; this
is not unlimited fresh-run/parallel-CI qualification.

The user questioned creating a separate development stack. Recommendation: share
the existing KDG development stack for integration with common Identity/Access,
and reserve disposable instances for destructive/reset/migration-failure acceptance.
Further separate Leave startup is held while reconciling this topology. Read-only
inspection confirmed the documented KDG run `99b7231c-0a5b-4bdb-98e8-3329564c526a`
still matches its protected native target/config marker on database port 55482.
No KDG startup, fixture write, reset, schema change or account mutation was performed.

## Remaining acceptance

- Reconcile shared development versus disposable acceptance target ownership and
  commands before changing either retained environment.
- Demonstrate actual synthetic Auth and restricted SQL smoke, setup failure blocking,
  repeatability and normal data-retaining stop against the chosen disposable fixture.
- Finish supported tool/dependency and affected npm workspace adoption evidence;
  preserve independent app deployment and Python owner locks.
- Generated-reference/Leave consumers, Entra callback and browser/device qualification
  remain their separate consuming-story gates.

`python3 tools/py/run_compose_supabase.py --check-only` passed; it applied no SQL.
Leave sprint tracking marks Epic 1/E1-ENV in progress, with no delivery completion.

## Impact decisions

Scaffold: extend the existing native environment owner; no competing orchestrator.
Shared UI: none. Agent context: existing safety/ownership rules suffice; no rule edits.
Documentation: this evidence, execution record and tracker. ADR: existing accepted
decisions unchanged; topology reconciliation belongs in the mutable environment contract.
No commits, production/provider operations, real grants or customer data changes.
