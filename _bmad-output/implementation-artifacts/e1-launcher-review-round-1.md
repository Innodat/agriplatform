# E1-LAUNCHER independent review round 1 — 2026-10-28

All three context-free review layers launched before collecting findings. Reviewed snapshot: `platform/deployment/.local/e1-launcher-coordinator/review.diff`, staged temporarily as `/tmp/e1-launcher-review-faqi8mrb.diff`. This is the launcher delivery scope against canonical baseline a266f9815c74bf189b560c7e6c8c14c8c3fb47ef; inherited hunks in shared files are preserved. No git index mutation.

## Blind hunter

B1. `platform/ui-business/src/hooks/use-current-apps.ts:33`: observation survives sign-out/account changes and revision increments only on explicit refresh. Reproduced by reviewer with existing browser fixture: load A, keep launcher open, set null, restore A with same token while holding new response. Hook reports complete and displays old links before fresh check. Invalidate observations across session transitions.

## Edge-case hunter

E1. `services/app-directory/discovery_config.py:18–22`: ACCESS_URL with nonnumeric port such as http://access:abc passes validation; authenticated discovery throws uncaught httpx.InvalidURL while anonymous probes succeed. Verify parsed.port and reject invalid/out-of-range ports.

## Verification-gap reviewer

V1. `apps/scribeswell/web/src/components/layout/Topbar.tsx:30,77`, `web/tests/launcher.spec.cjs:16`: expired authenticated fixture asserts wording/absent links/public reading but never clicks Sign in with retained user. Previous showSignIn && !user guard could be restored without failing current tests. Add dialog/credentials/cancel/preserved-passage coverage. Disposition patch.

V2. Exact anonymous response guards in host-release.py:262, record-production.py:113 and tls/renew.py:198 lack wrong-200-body rejection tests. Existing host curl, production-record and TLS fixtures always return correct bodies; failures test other conditions. Removing equality checks would leave tests green. Test old array/nonempty apps/unavailable/malformed JSON and no success recording. Disposition patch.

## Coordinator triage

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| B1 | medium | patch | Current hook lines8–34 retain observation A across null/B and accept its equal key/revision on return; host sessions omit generation. No new result is required before complete. Existing intent requires current fresh state. |
| E1 | medium | patch | Coordinator instantiated DiscoverySettings(_env_file=None, access_url='http://access:abc'); accepted value caused httpx.InvalidURL, which is outside the adapter exception tuple. Existing origin validator needs direct port validation. |
| V1 | medium | patch | Preverified regression gap: existing expired fixture never exercises newly enabled retained-user host dialog. Add focused interaction assertions without changing product behavior. |
| V2 | medium | patch | Preverified regression gap: exact-body guards have no negative-body oracle across three release paths. Add focused rejection evidence to current tests. |

Four separate root causes; no intent gap, bad-spec loopback or deferred finding. Small corrections add no public surface and guard only demonstrated states. Re-engage the same resumed implementation worker.

## Coordinator exception-path check

P1. Separate medium/patch finding in discovery_config.py's model_config: rejected short credential-bearing origins leak the supplied password through str(ValidationError), which startup/import sends to stderr. Reproduced with two synthetic values; no real credential used or printed. Set hide_input_in_errors=True in owning SettingsConfigDict and add focused error-text redaction evidence. Existing ADR-0023/spec diagnostics intent settles the correction.

## Follow-up parser exception check

P2. Separate medium/patch finding: urlsplit rejects a credential-bearing authority ending in U+FF0F with an NFKC ValueError that echoes the authority. Coordinator reproduced the synthetic password in str(ValidationError); hide_input_in_errors does not replace exception text. Catch parser/port ValueError and raise fixed safe text; add this demonstrated malformed-authority regression. Existing diagnostics intent settles the fix.

## Repair validation

The same resumed implementation worker repaired all six findings. B1 gained two same-session restoration browser cases; E1/P1/P2 gained direct port and credential-error cases, including the parser NFKC exception. V1 now clicks retained-user Sign in and cancels without losing the public passage; V2 exercises four incorrect200bodies through each success-recording path. Reviewers separately inspected their repairs and closed B1, E1/P1/P2 and V1/V2 with no remaining supported defect. Their follow-up was read-only; coordinator runtime results are recorded in Leave evidence. No finding was deferred and no intent/spec loopback was needed.
