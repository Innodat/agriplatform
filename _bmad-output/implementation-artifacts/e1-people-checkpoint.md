# E1-PEOPLE fresh-session checkpoint — 2026-10-27

## Resumed delivery state

The historical planning checkpoint below has now been executed. People implementation
and verification are complete; the approved spec is **done**, and the Leave tracker is
**review** under the existing epic gate. Three independent reviewers completed; two
findings were repaired and their original reviewers confirmed closure, none deferred.
Do not restart planning or predecessor reviews. Downstream delivery is not started.

Original baseline: `183b57d1789de9886f1c1e126d45fbc15b045fb4`; concurrent unrelated
commits have advanced HEAD and are preserved. No commits were made by this delivery.
The frozen approval SHA256 still matches the original value below.

Actual final results: People113tests, affected Access143tests, maintained positive-fixture
native41checks, real provider/Access/People/CLI16checks, typed consumer5tests and neutral
fixture7tests passed. Affected builder/types/schema/generation/OpenAPI/composition,
previous generated carrier, frozen bundle, hardened runtime and migration images passed.
Broad builder sandbox run timed out; one unrelated concurrent Studies release fixture
test failed on stale version/head expectations. Neither is represented as passing.

Evidence: `apps/leave/docs/testing/e1-people-evidence.md` and
`apps/leave/docs/testing/evidence/e1-people-20261027.json`.
Private logs/source manifests/owned-file inventory are under `.local/e1-people-20261027/`.
The exact approved Leave fixture is stopped, volume/history/failed fixtures retained;
temporary People/Access APIs and containers stopped. All original restrictions remain.

## Historical approval checkpoint

The user approved [the concrete People spec](spec-1-10-e1-people-own-employment.md).
Spec and Leave tracker are **ready-for-dev**. No People implementation or generation has
started; services/people does not exist. Resume implementation, not planning approval.
The frozen intent is approved and locked; SHA256: `efc9d22fa21a9d2deefbdd64e456ed559c85c020a98995b6ae903fbbca29848a`.

Use bmad-build and the current installed overrides. Model/BMAD research is complete;
do not repeat it. The completed coordinator run used
`_bmad/render/bmad-build/agriplatform-cc7e2d5786a0/bb796ada00c906bb038e/`.
Read the approved spec and its context, inspect current source, capture the new delivery
baseline and preserve unrelated work. Follow ATDD/TDD, actual native verification and
three independent review gates. Do not import other owners' server implementations or
hand-edit generated files. Keep approved delivery order and epic-level gates.

## Completed predecessors

- CONTENT-READ: all review repairs closed;159tests/49subtests, attribution, native HTTP,
  hardened image and128MiB/full same-account capacity recovery passed. No findings deferred.
- ACCESS-A, ACCESS-B and DISCOVERY: implemented, verified and independently reviewed.
  Discovery final2223Access/PtS tests,76native checks/17labels, positive Reference versus
  Leave eligibility, controlled migrations/recovery and hardened image HTTP passed.
  One verification finding fixed; no findings deferred. Specdone, trackerreview.

Do not reopen predecessor research/reviews. Access's delivered scope is complete, but
People explicitly includes a narrow new Access/Identity setup-reference projection and
HTTP interface for accountless controlled provisioning. It is part of this approved
spec, not an unfinished Discovery repair. Later consumers/adoption may extend Access.

Evidence: [Discovery checkpoint](e1-discovery-checkpoint.md),
[Discovery results](../../apps/leave/docs/testing/e1-discovery-evidence.md),
[Content checkpoint](e1-content-read-review-checkpoint.md), and
[handoff](../../apps/leave/docs/implementation-handoff.md).

## Fixtures and restrictions

No commits/pushes, production activation/migrations, live grants/adoption or customer
imports. Restrictions predate the model-selection trial. Preserve all unrelated dirty
changes, concurrent commits and fixtures; never reset or delete retained state.
KDG is untouched. Exact Leave acceptance run88a737dd-ad7b-429a-a83c-5d103716d659 and
qualification APIs are normally stopped; images/volumes/data/history retained. Content
API/Storage remain stopped. Native frames are private under ignored .local paths.

Discovery final frame `.local/leave-discovery-20261027/qualified-v3/` retains successful
and failed proofs, source snapshots and all cases. Its native129-app catalogue is an
intentional rejection case; do not reset it or reuse it for positive People proof.
Use new guarded scratch fixtures on the approved topology when needed. Existing
Identity26/Access19 reference/clean/previous cases and a separate positive review clone
are retained. Credentials/tokens stay private; refresh only synthetic authentication
when expired. Detailed custody is in Discovery checkpoint/evidence.

Pinned Python3.15/uv0.13.1 and Node26.11.1 tooling are already retained under
platform/deployment/.local. Discover exact existing paths/runbooks before installing.
The native guard is services/access/tests/identity_native_guard.py; host native/threadpool
checks require scoped tool escalation here. No root-wide npm test/build claim.

Next action: resume bmad-build step03 from the approved People spec. Preserve all existing
boundaries, implement the minimal generated service and its prerequisite contracts,
verify actual results, then complete independent review before advancing.

## Follow-up — 2026-10-28

The historical Studies release-test failure is resolved. Rerun first reproduced the
stale version/head fixture; test-only alignment with current owner constants plus an
explicit legacy-version negative case yielded9tests/12subtests passed. Runtime contract
and activation restrictions unchanged. See the People evidence follow-up.
