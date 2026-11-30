---
title: 'Verify retained private routes through the Leave cutover'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
  - '{project-root}/platform/docs/architecture/decisions/0023-structured-operational-logs-and-sensitive-data.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Qualify the protected production readbacks required before binding a
Leave startup and compatible recovery invocation. Check the same
authorized Scribeswell Studies note and its acknowledged save, and the
same authorized private PtS PDF before and after the change.

## Boundaries & Constraints

Use the current served gateway hosts and existing authorized browser
state with GET and HEAD only. Work against synthetic responses during
implementation. Keep credentials, context IDs, private URLs and
document contents in transient memory or the explicitly supplied
operator-owned 0600 input. Persist only protected fingerprints and
safe observations. Keep request time, response size and redirect
behavior bounded. Leave existing write and release authority in place.

| Scenario | Expected behavior |
| --- | --- |
| Same authorized note, committed receipt and PDF across phases | Record a comparable baseline and confirm exact synthetic equivalence. |
| Incorrect receipt identity or revision, unauthorized access, response drift or malformed data | Refuse and report a fixed safe reason. |
| Untrusted or malformed input, oversized response, redirect or transport failure | Refuse without exposing the supplied data or following a redirect. |

</frozen-after-approval>

## Code Map

- Work in the private cutover directory `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`.
- `apps/scribeswell/backend/personal_notes_router.py:85–98` and
  `personal_notes_storage.py::lookup` expose authenticated GETs under
  `https://api.scribeswell.com/scribeswell/api/studies/{study_id}/notes/{note_id}`
  and `/scribeswell/api/operations/{operation_id}` with the exact
  `note.create` or `note.replace` command.
  Require trusted TLS, exact frontend CORS origin, HTTP 200 and
  `private, no-store`. Check note and committed outcome IDs, command
  and revision, and compare canonical JSON fingerprints.
- `apps/pts/backend/file_auth.py:120` and `apps/pts/tests/resource_acceptance.py`
  show the existing context path `https://files.scribeswell.com/api/files/{context_id}`.
  Read using the already issued `__Host-pts-file` cookie. Require
  anonymous HEAD 401 and authorized HEAD 200, GET range 206 and full
  streamed GET 200. Check content length, strong ETag, consistent
  range, actual PDF header and full digest, with private/no-store,
  nosniff and no-referrer. The POST endpoints write state and are
  outside this check. Preserve current-session expiry behavior.
- The integrated proof in
  `integrated-owner-cutover-gateway-first-20261129/integrated_serving.py::prove`
  covers synthetic Save/reload. Its authenticated phase needs actual
  production browser state before the guarded release invocation.

## Tasks & Acceptance

- [x] `verify-retained-private-routes.py` — implement baseline and comparison,
  plus a reusable read-only observation function. Accept a strictly
  typed private input with canonical IDs and the single allowed cookie
  value. Build endpoints from fixed names. Enforce a total time bound,
  finite snippet and document size, no redirects and private output
  file custody. A compared receipt carries observation fingerprints
  and safe result fields, never bearer, cookie, URL or raw payload.
- [x] `test_verify_retained_private_routes.py` — cover every matrix row
  with isolated synthetic data and exercise the real TLS transport
  against an isolated test listener or a bounded connection double.
- Given a baseline made before cutover, when the same resources are
  checked during candidate or recovery serving, then a matching result
  is distinguishable from an unexercised or failed protected check.

## Implementation Notes

The user's existing staging and release approval covers this read-only
preparation. Actual live execution needs verified current browser state.
The local artifact changes no application runtime, scaffold, UI or ADR.
Implementation used GPT-6.2 Sol High. The initial focused suite passed
19 cases and controlled TLS verification covered trust and hostname
refusals. The hosted browser state remains unexercised.
The approved production Studies account has a saved note whose current
revision matches a `note.create` receipt. A read-only TLS connection
bound the sample privately using identifiers and the revision.
[Sample availability](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/studies-retained-sample-availability.json).

## Spec Change Log

## Review Triage Log

| Layer and finding | Verdict and route | Evidence |
| --- | --- | --- |
| Blind, malformed Studies blocks | High, patch | A synthetically stable note with null blocks passed while the normal browser rejects it. |
| Blind, private representation headers on anonymous PtS HEAD | High, patch | A 401 containing the private ETag, MIME and range metadata passed the original check. |
| Blind, trailing wire bytes | Medium, patch | The real HTTP parser clipped a full PDF response at Content-Length and hid the oversized wire response. |
| Blind, chunk framing | Medium, patch | The real reader accepted an incomplete termination and trailers outside the configured response bounds. |
| Edge, socket creation fallback | Medium, patch | Socket creation occurred before the per-address error handler, so a usable later family could be skipped. |
| Edge, incomplete HEAD headers | Medium, patch | The standard HTTP parser can accept EOF before the terminating empty line without reporting a header defect. |
| Edge, signed or oversized chunk framing | Medium, patch | The decoded-body budget does not bound framing the parser processes first. |
| Edge, trailing declared-length bytes | Medium, patch | The original test double reads extra bytes that the actual transport hides. |
| Edge, malformed nested note | High, patch | The probe checked the array container and did not check its blocks. |
| Edge, unauthorized file metadata | High, patch | Generic cache and safety headers were the only checks on the anonymous response. |
| Edge, interrupted receipt publication | Medium, patch | An interrupt can arrive after final link creation and before the success flag is set. |
| Edge, local disk timing | False | The frozen deadline requirement applies to network requests. Local custody reads have size limits and receipt publication uses the verified private filesystem. |
| Verification, DNS wait deadline | Medium, patch | The diagnostic mutation removing the resolver wait limit passed the original suite. |
| Verification, late competing receipt | Medium, patch | Tests held the target vacant or created it before input admission. A replacing rename mutation passed. |
| Verification, malformed nested note | High, patch | The original suite replaced the whole value, leaving a malformed accepted nested block unchallenged. |

## Verification

Run `python3 -B -m unittest discover -s <private-cutover-directory> -p test_verify_retained_private_routes.py`.
Record actual results and the remaining live prerequisites separately.

Final verification passed 28 focused cases and all 75 private
cutover-directory tests. Three independent reviews found and closed
the transport, receipt custody, private denial and note shape gaps.
The exact repaired transport also passed two production signed-out
reads. The authenticated comparison still needs current browser state
and an already-issued PtS file context.
[Qualification receipt](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/retained-private-probes-qualification.json) ·
[Signed-out production readback](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/retained-private-probes-live-anonymous-readback.json).
