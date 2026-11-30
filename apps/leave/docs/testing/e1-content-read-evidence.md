# E1-CONTENT-READ verified delivery — 2026-10-27

CONTENT-READ is implemented, independently reviewed and verified. All original and
loop1 findings were repaired; all three loop2 review layers completed before triage.
The three loop2 findings were individually graded medium/patch, then repaired and
verified. No review finding was deferred. The spec is done; the delivery tracker stays
review for the approved epic gate. DISCOVERY can proceed. No commits, production
activation or live adoption occurred.

[Final source-bound machine evidence](evidence/e1-content-read-review-loop-2-patches-20261027.json)
binds current source, generated OpenAPI, proof drivers, offline bundle/archive and
image. [Pre-patch loop2](evidence/e1-content-read-review-loop-2-20261027.json),
[loop1](evidence/e1-content-read-review-loop-1-20261027.json) and
[original](evidence/e1-content-read-20261027.json) are historical. Their single-HEAD
recovery check did not establish complete capacity recovery; final proof requires
same-account reacquisition of all slots. Private frames, credentials, partial inventories
and failed attempts remain under `.local/leave-content-read-20261027/`.

## Repairs and meaningful verification

| Finding | Final behavior and evidence |
| --- | --- |
| L1-B1 / L1-E2 | HEAD completion waits for successful terminal send; send failure records failed. Direct ASGI and actual middleware/threadpool tests. |
| L1-B2 | Starlette routing404/405 uses canonical v2 errors;405 retains Allow. Unit and actual image HTTP. |
| L1-E1 | X-Content-Error-ID carries typed bodyless HEAD errors. Producer/client/generated OpenAPI agree; unsafe/missing IDs fail safely. Actual HTTP/client409. |
| L1-V1 | Persisted GET/HEAD requested/started/completed events retain exact content ID, operation UUID, configured executor, distinct initiator actor and account. Host and hardened image SQL inspection; oracle rejects missing/confused fields. No runtime SQL grants added. |
| L1-V2 | Both original account slots and all16global slots are reopened with the same eight accounts, two each. Excess stays429. Deliberate single-permit leakage fails the qualification oracle. |
| L2-E1 | The existing absolute transfer deadline includes terminal GET and HEAD sends. Focused regressions first failed, then passed. |
| L2-E2 | Existing bounded teardown/terminal audit survives middleware cancellation. Actual app middleware and actual threadpool reproduce missing read_failed before the fix and persist it after. |
| L2-V1 | Wrong ETag, wrong/missing selected version and incorrect Content-Range return canonical503 before binary reads; upstream closes and capacity recovers. In-memory removal of each guard fails its targeted tests(1/2/1). |

Focused loop2 patch regression:3 failed/4 passed before repair,7 passed after repair
outside the sandbox. Full affected suite: **159 tests and49 subtests passed in9.56s**.
Child related suite52 passed(overlapping). Synchronous ASGI/threadpool execution needs
sandbox escalation; sandbox-distorted results are not counted as valid evidence.
Earlier HEAD/error red8/green54 and native-oracle red3/green9 remain retained. Actual
qualification exposed a metadata-vs-byte URL handoff bug, reproduced/fixed by a regression.
Its failed attempt remains. A10s total admission budget expired after successful3–4s
preflights; the final bound uses30s per serial preflight plus10s overhead(max490s),
within900s stream ceilings. No expected byte/capacity/attribution result was relaxed.

## Actual final image and native proof

Image: `sha256:2d65363ab546534f9d4407ab7cb833fa826be1098830050c6306161611d60518`.
Python3.15.0/uv0.13.1 frozen offline packaging, complete verified archive/context and
in-image source verification pass. Actual UID65532 readonly hardened container has
private policy mount, dropped capabilities and no adoption tools. HTTP checks pass
exact bytes/ranges/If-Range/HEAD, canonical errors, owner/app/scope denials, malformed
credentials, legacy410, staging replay and persisted read attribution. Shared
network-disabled Content smoke passes.

The final image transferred **134,217,728 bytes in131.572s**, with correct SHA256 and
**7,528,448-byte RSS growth**, below64MiB. The native proof closed36streams:18initial
disconnects and18verification streams. It reacquired both original account slots and
all16global slots across the same eight accounts; excess stayed429. A successful HEAD
alone is never the recovery oracle. Journals retain all held-batch/admission phases.

No SQL/provider/publication/adoption/recovery change occurred in loop2. Their loop1
clean/previous/repeat/failure/retry, restricted SQL/RLS, synthetic adoption/mismatch/replay,
eight-way finalizer race, atomic failure/recovery and retained legacy characterization
proofs remain supported by unchanged owning-source hashes in final machine evidence.
They are not claimed rerun on this image. Synthetic canonical-ID adoption is not a real
application inventory or live adoption approval.

## Commands and remaining release gates

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 60 .local/leave-content-read-20261027/owner-env/bin/python -I -B -m pytest -p no:cacheprovider services/content-service/tests platform/deployment/tests/test_content_policy.py platform/deployment/tests/test_content_consumer_contract.py platform/deployment/tests/test_gateway.py platform/deployment/tests/test_host.py platform/deployment/tests/test_release.py -q`
- `python3 tools/py/run_compose_supabase.py --check-only`
- `python3 tools/py/run_compose_supabase.py --check-only --identity-authority owned --no-seeds`
- `python3 platform/deployment/release.py check`
- `python3 platform/deployment/tests/container_smoke.py --images .local/leave-content-read-20261027/review-loop-2-patches/images.json --only content`
- Actual HTTP/container/large modes use the [guarded native drivers](../../../../services/content-service/tests/NATIVE-PROOFS.md), exact image, explicit private inputs and exclusive outputs. HTTP/container modes use bound admin inspection solely for persisted attribution. Exact result/source hashes are retained in final machine evidence.

The bound Leave run, isolated Storage, host API and Content container stopped normally;
all volumes, scratch databases, images, old/new containers, credentials and journals
remain. KDG was untouched. No startup migration or production activation occurred.
Shared CI clean-checkout owner packaging remains an explicit PTS-ADOPT activation
prerequisite; manual image proof does not establish automated production builds.
Consumer activation gate blocks incompatible PtS release. Browser/session/PtS cutover
remains PTS-ADOPT; Azure/expiry/cleanup qualification remains later E4 scope. Scaffold,
shared UI, agent context and accepted ADRs have no new impact.
