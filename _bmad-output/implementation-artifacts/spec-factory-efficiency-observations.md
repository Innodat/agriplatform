---
title: 'Make factory efficiency controls effective and observable'
type: 'chore'
created: '2026-10-29'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: 'e16d441ff26cee838f81fe118f980c7971c1745f'
context: []
---

<frozen-after-approval reason="user requested action on immediate bottlenecks and practical automation2026-10-29">

## Intent

Make the existing factory trial observable without adding another delivery lifecycle.
Codex already stores local usage, but the trial does not aggregate it; global workers/
factory_controls settings are rejected by the installed client's strict parser.
Add a small local usage reader and turn-completion callback, supported project defaults,
an additive BMAD completion instruction, accurate scaffold guidance and a bounded CI
check. Preserve Sol High for consequential work and the existing Terra Medium eligibility
and same-capability review rules. User authorization covers this corrective batch during
E1, preserving the inherited dirty tree. Global/protected config installation requires
the filesystem's separate escalation after the change is concrete and tested.

Use allowlisted metadata/token records only; never retain prompts, tool arguments,
responses, credentials or business content. Do not sum cumulative token counters or
fork-inherited requests. Report configured model, token/cache counts, observed completed
turn duration and coverage; these are not actual routed-model guarantees, invoice cost,
human effort, active model compute or inferred acceptance/repair quality. Correlate a
delivery with its explicitly provided existing spec and root thread, including available
descendants, and preserve unknown values. Collection never invokes a model or network.

Given duplicate usage/fork histories, collection counts each original response once.
Given another repository, notify does nothing. Given missing/malformed/partial records,
it reports limited coverage without exposing source content or blocking product work.
Given repeated notifications, one atomic thread snapshot is refreshed without duplicating
usage. Given a spec completion call, its observed status is correlation, not independent
proof of acceptance. Validate these behaviors with synthetic sensitive sentinels before
implementation, then backfill actual repository usage for an honest baseline.

No product runtime, native fixtures, migrations, release activation, broad scaffold
redesign, removed review layer, forced model downgrade or new workflow gate. Do not
commit inherited work. The former deferred-helper decision is superseded only for this
small observational utility, not the earlier enforcement/session-orchestration design.

</frozen-after-approval>

## Implementation Notes

Planning: no unresolved user intent or irreversible operation. Small standard-library
tooling/configuration footprint; parent implements inline and uses one context-free
review under the installed oneshot route. Global config remains untouched until its
reviewable installer passes tests and filesystem approval succeeds.

Code map: tools/codex_usage.py + tools/tests/test_codex_usage.py (new local reader);
tools/install_codex_factory.py + tests (targeted installation); platform/docs/development/
bmad-codex-usage.md (current policy); _bmad/custom/bmad-build{,-auto}.toml (exposed
on_complete field only); AGENTS.md managed scaffold pointer (one stale factual line);
.github/workflows/factory-checks.yml (new non-deployment checks).

Impact: scaffold runtime unchanged; shared UI none; agent context corrects stale pointer;
documentation describes actual automation/limits; existing ADR0023/0059 remain sufficient;
no database changes. CI tests only existing bounded profiles and the new local utility.

Implementation: added local allowlisted per-response aggregation, fork/dedup protection,
idempotent private turn snapshots and explicit spec/root start markers. Legacy/missing
usage stays limited. Added supported-config installer with preimage guard/backup,
quiet exposed completion instructions and non-deployment CI checks. Root AGENTS edit
rewrites only its stale CLI pointer; local proposal/ledger preserves all other content.

Verification: observed initial missing-module RED for both new utilities. Fifteen Python
behavioral tests now pass. Two review findings were reproduced RED and patched: missing
counters falsely counted zero, and unlinked subagents hidden by root filtering. Independent
reviewer verified closure. Existing four builder files passed 17 tests. Both BMAD resolver/
render checks preserve all review layers and explicit model routing. Actual config
installation/strict-client validation remains the final filesystem-approved step.

## Review Triage Log

- Medium / patch: incomplete per-response counters claimed measured zero. Require all
  observed counters; regression fails before correction and passes afterward.
- Medium / patch: root filtering hid unlinked subagents. Preserve an observation-window
  count without assigning those requests to the spec; regression RED/GREEN observed.
- Follow-up independent review: both closed; no supported remaining issues.

## Final verification and limits

- Approved installer applied the reviewed correction. Global backup:
  `/home/ck/.codex/config.toml.factory-ff82830bf2f88d09.bak`. No auth, provider,
  permission or trust setting changed. Project defaults are in `.codex/config.toml`.
- Actual installed Codex 0.165.0 strict startup config check changed from an unknown
  `workers` field error to exit 0 with valid startup JSON. Active sessions are not
  claimed to have reloaded their settings.
- Direct real-rollout notification invocation wrote a 0600 thread snapshot; supplied
  private sentinel messages were absent. Automatic end-of-turn delivery awaits a
  fresh client session; this direct check does not claim that restart happened.
- Actual clean copied-root builder-only npm-ci passed with Node 26.11.1/npm 12.2.0,
  existing qualified cache and the CI's lock/workspace/script policy. First attempt
  selected bundled npm 11.20.0 and the wrong cache; it failed without modifying the
  checkout. Correct selected npm/cache passed in 1.915 seconds. The online GitHub job
  is not claimed to have run. No native/browser or product acceptance rerun applies
  to these tooling changes.
- Final 16 Python tests pass, plus 17 existing generator checks. Source/fixture test
  timestamp correction is recorded: a future synthetic event initially had an
  earlier real filesystem mtime and was correctly skipped; fixture mtime now matches
  its declared observation. Expected assertions were not weakened.
- Baseline at 2026-10-29T06:41Z: 367 repository sessions, 348 with supported usage,
  14,794 requests; Terra Medium 40 requests. These span applications/services, include
  100 unlinked subagents and 22 ignored malformed/incomplete records, and are not an
  accepted-story comparison or invoice. The existing input cache is extensively
  used; raw input-token volume must not be interpreted as uncached billing.
- The current task's begin marker was installed midway through implementation, so
  its correlated report is explicitly partial for this task. Existing earlier
  sessions cannot acquire a truthful retrospective task-start boundary.
- Existing overrides retain all review layers; new snapshots resolve quiet
  completion collection. No model downgrade, new enforcement gate, product change,
  migration, release, commit or push. User's active E1 tree remains preserved.

Evidence: `.local/factory-efficiency-20261029/` contains preimages, context proposal/
ledger, baseline, clean-install and strict-config results. Private observation
snapshots are under ignored `.local/factory-usage/`. Actual model billing and isolated
model compute remain unavailable; no saved-cost or speed improvement is claimed.

Final capacity correction: a new RED regression showed that three spawned-agent slots
cannot accommodate the retained implementer plus four Auto reviewers. Set capacity
to five; the installer recognizes only its exact previous owned profile for this
correction. Arbitrary existing project configs still refuse replacement. Applied under
filesystem approval; strict client validation passes again. All 16 Python tests pass.
