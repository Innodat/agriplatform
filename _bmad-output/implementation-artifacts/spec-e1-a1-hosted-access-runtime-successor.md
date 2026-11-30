---
title: 'Leave E1 hosted Access runtime successor'
type: 'feature'
created: '2026-11-25'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '7d3781317d6bd18b4ff476cb5671c5b6333db343'
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/platform/docs/architecture/contracts/access-pooling-and-own-decisions.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-access-leave-own-context-owner.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Make the existing Access combined own-context operation available in a local
release candidate for the hosted Leave pilot. The live Access image lacks
the operation used by the reviewed D5 consumer.

## Boundaries & Constraints

Start from the clean exported Access source at
`7d3781317d6bd18b4ff476cb5671c5b6333db343`. Its Access bytes match
the shared release source `59e2c8884cad24bb2f6e99fc519b2e6dc5bc9d84`.
Preserve existing authorization, transaction behavior and deployed
consumer contracts. Reuse the approved combined operation and its
authorization tests. Retain the true hosted migration histories.
Limit this item to source preparation and offline verification. Production
image publication, native hosted qualification and activation retain
their existing gates.

</frozen-after-approval>

## Code Map

- All candidate edits belong under
  `.local/e1-d5-hosted-runtime-20261125.Nd2jTe/access-source/services/access/`.
  The maintained owner and frozen shared-release checkout provide reference bytes.
- `capability_check.py`, `capability_contract.py` and `main.py`
  own request admission, operation schema and application integration.
  Keep the predecessor's error and provider modules. The current owner
  implementation supplies the tested combined request and response rules.
- `identity_context.py` owns the short read-only transaction. The approved
  query combines two calls to the existing organization capability
  function in one statement. Keep the hosted predecessor's connection
  owner, deadlines and transaction policy.
- `tests/test_capability_check.py` supplies the legacy controls and the
  candidate regression suite. Use the maintained owner's combined cases.
  Regenerate the candidate's OpenAPI and TypeScript contracts through the
  existing commands, and verify the Docker context includes the source.

## Tasks & Acceptance

- [x] `tests/test_capability_check.py` — observe the missing route on the
  predecessor before porting the owner change. Verify current same-organization
  read/manage, read-only grant, missing/revoked authority, foreign rows, malformed
  input, wrong caller, provider failures, and no-store response behavior.
- [x] `capability_check.py`, `capability_contract.py`, `identity_context.py`,
  `main.py` — port the additive operation and bind it to existing hosted reads.
- [x] `openapi.json`, `contracts/generated/` — regenerate and verify
  the contract. Run the focused and adjacent capability, current-session,
  preference, discovery and Studies regressions.

Given the predecessor test client, when a Leave caller invokes the
concrete operation, then the initial acceptance check observes 404.
Given the candidate and current permitted inputs, when it invokes the
operation, then one bounded read-only statement yields the required read
decision and an independently bound optional manage decision. Given
denied, malformed or inconsistent inputs, when the operation runs, then
the established typed error preserves nondisclosure.
Given existing callers and deployment schema inputs, when the candidate
is verified, then the predecessor contract and migration source are
preserved apart from the additive operation.

## Implementation Notes

The coordinator selected the retained source as the candidate base and
applied standing BMAD-ready implementation authority to this local
release task. The accepted contract and local proof stay authoritative.
Record exact checks, limitations and protected follow-on evidence here.

The predecessor RED observed 404. The candidate passed 629 tests across
21 modules, including 33 focused cases, and the coordinator independently
passed 27 route-specific cases. OpenAPI and generated TypeScript checks
passed. All 423 other Access file contents remain byte-identical. The
retained Studies readiness artifact binds four changed runtime modules.
Its successor must be issued through the existing source-bound owner
qualification. Ten supplemental cleanup guards passed in a separate test
copy using the existing helper missing from the retained revision. The
current session HTTP, catalog and host-policy checks passed. The
candidate's pinned offline Access runtime packager and verifier passed.
[Candidate evidence](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/access-candidate-audit.json) ·
[Verification commands](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/access-candidate-verification.md) ·
[Package](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/access-package.log).

The two review repairs changed tests only. All 19 targeted cases passed,
then the coordinator ran the 21-module suite again and observed 630
passes with the existing Starlette deprecation warning. The pinned
runtime bundle still verified, and the successful disposable test copy
was removed. The local source item is complete. The typed hosted proof,
candidate Studies readiness and controlled activation remain gated.
[Final regression](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/access-coordinator-regressions-final.log) ·
[Final bindings](../../.local/e1-d5-hosted-runtime-20261125.Nd2jTe/bundle-bindings.json).

## Review Triage Log

| Finding | Disposition |
| --- | --- |
| Duplicate selector fixture used two nulls | Medium, patch. A last-wins decoder also rejects a null UUID. Use distinct valid UUIDs to require the closed duplicate check. |
| False manage presence with populated fields lacked coverage | Medium, patch. Verify the binding refuses the contradictory row instead of reporting read-only authority. |
| JSON bytes with a text/plain header reach the new operation | Low, rejected. The approved private operation uses the shared bounded decoder and requires valid JSON, the paired service key and the current bearer. An independent header restriction would change the reviewed producer's behavior. |
| Predecessor Studies artifact fails against successor runtime | High, held at the existing activation gate. Independent validation observed stale predecessor hashes and a passing candidate-hash control. The deployed runtime needs a candidate-qualified Studies artifact. |
| Retained native qualifier does not accept the combined operation | Medium, deferred to the source-bound hosted proof. Independent preflight reproduced the refusal. Use the maintained combined-route qualifier and bind the hosted fixture and candidate. |
| Offline tests do not execute the combined SQL against the hosted role | Medium, deferred to the same hosted proof. The fake connection supplies expected rows, so actual database execution and revocation remain separate evidence. |

## Verification

Use the selected Access Python 3.15 environment from the candidate owner
directory. Keep the expected red and the exact commands/results in the
private continuation frame. Production PostgreSQL compatibility and
packaged owner behavior require a separately bound hosted proof.
