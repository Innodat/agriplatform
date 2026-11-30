# E1-ID-B current-session dependency repair — 2026-10-29

E1-REF is closed. PtS adoption investigation found an approved ID-B prerequisite missing from current code: a restricted Identity check of the verified bearer’s exact live provider session. This is a dependency repair within E1-ID-B, not a new epic or reopened product decision. Earlier ID-B closure remains evidence for its delivered mapping/preferences scope; it does not establish this later accepted session contract. E1 remains unfinished.

## Authority and current source

- `platform/docs/architecture/contracts/content-ownership-and-authenticated-read.md`, concrete adapter and consolidated approval: verified existing JWT, same live `auth.sessions`, a two-second total check, no positive cache across logout, narrow Identity ownership. PTS-ADOPT owns cookies, contexts, native browser and ingress adoption. Content owns neither Auth sessions nor application permission.
- `services/access/studies_identity.py::live_account` currently calls the configured Auth `/auth/v1/user`, checks current verified account, then returns only its UUID. Neither this nor current owner modules bind `session_id` to an Identity-owned restricted native check.
- `actor_display_{contract,http,native,runtime}.py` provide optional activation, dedicated caller policy, bounded cancellation/private diagnostics patterns. Reuse patterns without expanding their actor-display credential or importing another service’s runtime implementation.
- `identity-migrations/versions/0028_actor_displays.py` is the current predecessor. Preserve accepted history, pinned references and another owner’s concurrent work. Check current head before allocating successor revision0029.
- `identity_baseline.py`, ordinary owner Alembic environment and `platform/docs/development/migration-verification.md` own controlled migration/postconditions. New native proof must test actual permissions; doubles cannot prove them.
- `deployment/verify_runtime.py:SOURCES`, `package_runtime.py`, Docker closure, manifest, OpenAPI exporter and generated client are required owner-consumer adoption points. No startup migration.

## Selected verification design

Use remote verification of the exact unchanged bearer through the configured provider `/user`, with public API key and redirects disabled. Only after successful provider verification, strictly parse that same token and bind its subject to the returned user, exact configured issuer/audience, expiry/not-before and nonzero canonical session UUID. This is authenticated-credential claim extraction, never trust in an independently decoded JWT. A bounded response reader and the original monotonic deadline cover provider, SQL and owned cleanup. Invalid/revoked credentials differ from unavailable verification; never forward raw dependency errors.

Pinned upstream Auth2.197.0 source confirms signature verification precedes user/session loading; the user handler also checks audience. This supports the selected remote-verification design; it does not replace native qualification. [Authentication middleware](https://raw.githubusercontent.com/supabase/auth/v2.197.0/internal/api/auth.go), [user handler](https://raw.githubusercontent.com/supabase/auth/v2.197.0/internal/api/user.go).

Actual qualification later establishes the important limit: this selected provider returns200 for signed wrong-issuer/wrong-audience/missing-session/foreign-session examples; the Identity adapter independently rejects all four. The handler’s request-audience comparison alone is not proof of the configured application audience. Preserve strict extraction plus exact native pairing. The closed typed400 fallback is source/CPU-tested, not claimed as the observed wrong-audience native response; the real provider/owner status matrix is retained with the final native proof.

The same upstream version’s local logout removes the selected session; session validity includes `not_after` and configurable timebox/inactivity/assurance policy. Bind the proof to the actual selected policy, reject unsupported configured policy rather than claim universal validity, and test the exact account/session association. [Logout handler](https://raw.githubusercontent.com/supabase/auth/v2.197.0/internal/api/logout.go), [session model](https://raw.githubusercontent.com/supabase/auth/v2.197.0/internal/models/sessions.go).

HTTP choice: dedicated optional `POST /v2/identity/current-session`, `Authorization: Bearer …` plus distinct server-held `X-Service-Key`. Empty body, no query or caller-selected identity. Return only account/session, credential expiry and UTC observation. Dedicated PtS session service key, optional previous key, and a dedicated execute-only native role; no reuse of Access authority or actor-display credentials. Absent activation remains denied; partial configuration fails startup safely. Schema closed; responses private/no-store; no cookies or user-facing session UI here. A successful proof is identity evidence, never an app grant.

## Isolated native qualification

Approved synthetic Leave run: `88a737dd-ad7b-429a-a83c-5d103716d659`, guarded by `services/access/tests/identity_native_guard.py`; retained database ingress55582. The positive People source is `.local/e1-people-20261027/positive-people-private/fixture.json`, database `pep_88a737ddad7b_637fdaa0`. Read credentials privately; never print them. Create one unique clone; never reset, reprepare, terminate sessions on or mutate this source. Reference’s `reference_native_fixture.py` supplies source/run/clone custody patterns but authenticates against retained Auth55581, so its Auth calls cannot prove clone-local revocation.

Create an explicitly separate owner-local fixture adapter for a fresh labelled GoTrue container using the approved immutable selected Auth2.197.0 child image. Its Auth database must be the same fresh clone Identity reads. New loopback ingress, fixed resource bounds, no mounts, no restart, no provider logging, explicit issuer/audience, fresh synthetic signing material; disable external providers/signup/hooks. Normal password sign-in, refresh and local logout reach only this owned provider. Revalidate container/image/labels/network/port before stop/remove. Preserve failed attempts and private state, publish success after confirmed unforced cleanup. Never silently repoint the closed `create_profile.py` ENV helpers. Shared cluster roles are global: no retained passwords/memberships reset; custody-marked new roles or a genuinely isolated cluster are required.

Selected tools: qualified Python3.15 environment `platform/deployment/.local/access-organization-check-20261022/owner-env/bin/python`; Node26.11.1 at `.local/kdg-toolchains/18d3de94-7ff0-4464-bc99-3e7b5a813395/payload/node/bin/node` under `platform/deployment`; uv0.13.1 in `.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/uv/uv`; durable cache `.local/e1-ref-uv-cache` under the same deployment directory. Read affected package docs for exact generated-client commands. Socket/Docker operations need sandbox escalation; authorization is fresh guarded local qualification only.

## Related PtS readiness findings retained

PtS still uses org-bound `/v1/check` and legacy signed reads, deliberately rejected by the new owners. Its approved account/corpus transition must preserve domain data and explicit selected partition associations. Checked-in historical counts do not establish a current approved adoption export; exact selected partition/content/provider byte bindings remain a runtime inventory input. Do not merge all partitions.

Accepted transport needs a dedicated application file host; sharing `api.scribeswell.com` with cookie Path/name alone is not approved isolation. Public PtS stays `scribeswell.com/pts` under ADR0065. A dedicated same-site file hostname is a deployment input, not a new product preference. Extend manifests/gateway with per-app hosts, narrow routes/CORS/TLS/stream budgets during PTS-ADOPT; no hostname, DNS or certificate is currently verified. `files.pts.scribeswell.com` is only a possible example, not a selected target.

Actual A1 Entra and VERIFY hosted target references were requested asynchronously and remain unanswered. No live migration/grant/provider/DNS/deployment operation, retained fixture reset or commit is authorized by this repair. Never read/run/copy/hash `apps/kdg-capture/migrations/tests/schema_fixture.py`. Preserve all concurrent work.

## Impact decisions

Scaffold: no new generic generator/session engine; record the narrow HTTP contract for later application consumers. Shared UI: none. Agent context: existing owner/privacy/migration rules suffice. Documentation: Identity runbook, contracts, delivery evidence and handoff updated with actual support/limits. ADR: implement the accepted adapter; no decision change or historical ADR edit.

## Owner delivery evidence — 2026-10-29

The missing adapter/routine is now implemented and qualified on fresh synthetic
clones through actual GoTrue2.197.0, including the packaged service image. See
`apps/leave/docs/testing/e1-current-session-evidence.md` for source/image bindings,
actual commands/results, failed attempts and remaining consumer/hosted limits.
No accepted planning decision changed. This closes only the implemented Identity
prerequisite after the BMAD review gate; E1 and PTS-ADOPT remain unfinished.
