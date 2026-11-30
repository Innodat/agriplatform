# E1 composed draft editor opening

**Status:** Approved concrete contract — user approved the delivery spec and continuation on 2026-11-08; implementation/verification pending.

**Owner:** Leave. Implements [platform ADR-0066](../../../../../platform/docs/architecture/decisions/0066-composed-form-opening-data.md).

**Delivery:** [composed editor opening spec](../../../../../_bmad-output/implementation-artifacts/spec-leave-composed-editor-opening.md).

## Scope

Opening an existing, newly started or resumed draft returns the data needed to present
its editor through one Leave HTTP read. Bookmarked draft navigation does not first fetch
draft-context. Discovery without a draft keeps its existing context endpoint. Save,
operation recovery, explicit Review saved draft, discard and submission contracts do
not change. Existing read/context/choices routes remain compatible.

## Additive HTTP operation

`GET /v1/organizations/{org_id}/drafts/{draft_id}/editor`

Use the current bearer contract, UUID validation, organization/employment ownership,
current read/manage/session checks, total preparation budget, response bounds and safe
error envelope. Unknown/repeated query parameters are rejected. No browser-provided
employment, account, authorization decision or configuration bypass is accepted.

A strict active response contains:

- `context`: the existing extended ready preparation/context shape, including the current
  scope generation and active-draft summary needed by the visible My Leave background;
- `draft`: the existing active current-read shape, with exact input-v1, revision,
  editability, notices and attribution timestamps;
- `choices`: the existing strict Choices shape, resolved against this saved input's
  selected type, including permitted modes and independent selected availability.

A discarded response contains the current context and existing discarded draft shape,
with no choices. The schema must distinguish active/closed results and reject impossible
combinations. No input or options are disclosed on authorization/setup/ownership failure.
The frontend validates organization, requested draft, context and selected-type bindings;
unknown fields, malformed combinations and mismatches fail closed.

Call current preparation once per opening execution. Reuse its authorized context for
local draft, background-summary and choice queries directly; do not loop through the
application's HTTP routes or repeat the choices endpoint's authorization. Read the draft
and its local scope summary in one bounded Leave transaction/snapshot.
Choice retrieval retains its owner snapshot and bounded pagination. Do not claim a
cross-service or cross-transaction atomic snapshot. External service waits remain outside
local database transactions. This read performs no writes or repair.

People's current discovery -> Leave timezone -> effective employment sequence remains
unchanged in this first delivery. Removing the extra bookmarked preparation and options
HTTP call does not authorize employment lookup before RLS scope is known, a privileged
locator, another owner's tables, or local reinterpretation of People history.

## Frontend behavior

One opening request covers Open application, successful start/resume receipt navigation
and authorized direct/bookmarked navigation. Render the editor after the complete active
response. Seed its options for that exact organization/draft/input generation; mounting
must not fetch the same initial catalogue again. Keep the existing choices endpoint for
explicit refresh, pagination and genuinely changed selections. A saved selected type
outside the first page remains resolved through the selected result. The ordinary list
is bounded at 100; larger lists keep the existing More/pagination exception.

Only a matching newly created start receipt plus matching read revision permits the
existing first-choice initialization. Resumed/direct/restored blanks remain blank.
Confirmed obsolete type/mode repair preserves useful independent input, issues notice
and uses normal autosave; GET never repairs stored data. An unavailable choices query
is not evidence of obsolescence. Preserve missing/invalid timezone and read-only cases.

If required initial retrieval fails, show the existing opening failure and Retry the
whole operation. Do not expose a partial editor, add an options-unavailable opening
variant, create a new draft, or change operation identity for a committed start. Restore
the exact authorized target on Retry. Late responses cannot cross account/organization,
replace a newer opening or restore denied metadata. Existing denial clearing, task
focus/background, Close/reopen and current-auth behavior remain.

Subsequent option refresh/pagination does not reload the draft or replace unsaved input.
An explicit Review saved draft is the existing deliberate replacement operation. Saving
input remains independent of choice retrieval and later-action setup under ADR-0049;
no save, submit, discard, deadline or revocation guarantee is weakened.

## Measurement and acceptance evidence

First add a tested browser-native click-capture -> rendered input/choice readiness
observation alongside existing runner Open timing. Correlate each observation with its
completed intent, scope and successful read(s); reject missing/stale/duplicate readiness.
Record only safe attempt/site/time fields, not entered values, tokens or response dumps.
Include read-only readiness characterization separately from editable load samples.

Keep existing runner Open/save/Close boundaries and ceilings as acceptance measures;
new browser-native timing is supplementary and must not replace, shorten or subtract
from prior results. Attribute request timing from clock-local browser events, not delayed
Node requestfinished receipt times. Report unresolved runner/DOM gaps explicitly.

Use exact preimage-bound pre-change and current maintained/fresh production-mode sources
on the same compatible retained fixture for one declared baseline/current/current short
comparison. Preserve 20 real fresh sessions, all-context 100ms/10Mbps shaping, 500 employees,
at least100000 outcomes, 30s warmup/60s measurement, 240 saves and12Open/12Close with
normal phased cadence. Do not repeat until pass or pool percentiles. Report all outcomes,
actual counts/windows, call counts, browser/runner distributions and total invocation
cost. Short remains performance_qualified=false and12journeys a coarse maximum-sensitive
screen. If current latency does not improve, investigate and report rather than promote
an unproven improvement. An unshaped diagnostic, if needed, remains separately labeled.

At the performance checkpoint run the unchanged ordinary both-scale qualification:
500/1000,120s warmup and at least600s measurement,2400saves and at least100Open/Close
per scale, existing2s/3s/3s p95 criteria. Preserve exact membership, current-source/asset
custody, raw failures, actual resource identities and unforced exit/noOOM checks. Do not
repeat completed toolchain/predecessor qualification for freshness. Earlier D2-B passes
and failures retain their original identities and scope.

## Required behavioral cases

Prove one opening request and one preparation (no initial context/choices waterfall),
selected-outside-page and obsolete selection, created/resumed/direct provenance,
initial failure/whole Retry, discarded/setup/read-only/missing-timezone results, current
access and cross-scope refusal, late responses and denial metadata, refresh during edits,
explicit Review and independent save. Use focused RED/GREEN, actual restricted-role
HTTP/browser consumption and generation/adoption/recovery/preservation checks.

## Scaffold and release

Add an opt-in `web.leave-editor-opening.v1` composition requiring the existing editor.
Use new owner seeds/variants and an exact additive adoption transition; preserve every
qualified predecessor template and deliberate owner customization. Update managed
OpenAPI/types/tests through owning tools; never hand-edit generated outputs.

The platform convention is reusable; Leave's DTOs, People rules and save algorithm stay
in Leave. Shared UI or agent-context impact may be none with recorded rationale. No
universal runtime options/form service, new dependency, permission cache or database
migration is required for this slice.

New API precedes activation of its frontend consumer. Previous frontend/read/choices
contracts keep working with the new API; rollback the consumer before reverting an API
that lacks the added route. Record compatibility/recovery verification under ADR-0020;
no publication or deployment is authorized here.
