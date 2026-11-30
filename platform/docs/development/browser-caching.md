# Opt-in authorized browser JSON reuse

The [browser-cache helper](../../browser-cache/README.md) is proven with PtS corpus
JSON. It supplies scoped/versioned storage, bounded persistence, conditional JSON
reads and total request deadlines. Applications own eligible routes, payload shape,
request coalescing, authority/session lifecycle, filters, refresh presentation and
errors. This is an opt-in convention; existing applications acquire no caching
policy or offline capability.

Current server authorization remains mandatory under ADR-0019. Each conditional
request authenticates and checks current capability before returning 304. The
validator includes account scope, request selection, stable evidence and a semantic
projection version. A format/projection change invalidates prior bytes. A matching
validator reuses a body only after the server accepts the request. Access outages
cannot unlock persisted data; confirmed denial clears protected state and cache.
Preserving already rendered content during an ordinary retryable refresh is separate
from authorizing restored bytes on a new load.

Scope by application, API base, verified account, exact canonical path/query and
cache format. Never persist authorization headers or other credentials. Include an
organization partition in both cache keys and server validators for organization-scoped
data; PtS proves account-scoped reuse only. Header-only organization selection must
also be represented in the cache key before another application adopts this helper.
Validate the application payload shape as well as the helper's envelope; quota, corrupt
JSON and unavailable storage must fall back to the network/memory. Invalidate guards
on sign-out/account or session replacement, cancel obsolete reads, and prevent late
responses from restoring/persisting old-account content. Storage deletion is best
effort if the browser refuses storage access; cached bytes confer no authority.

Keep rendered reading state stable across focus/visibility refresh. Deduplicate
bursts and in-flight checks, use a total deadline that covers body parsing, and
provide a visible Retry after a bounded failure. Reserve stable status space to
avoid moving text during background checks. Keep filters, scroll and disclosures
until a new authorized representation or explicit navigation changes them.

Private bytes remain on authenticated current-authorization routes under ADR-0055.
Do not cache private files, download sessions/contexts, exports or auth decisions.
Retain each application's existing file-cleanup/recovery owner and test these flows
with the consumer. Copy/export can fetch full citation/evidence freshly even when a
lean reader projection omits duplicated citations.

For cross-origin reads, every gateway hop must allow `If-None-Match` and preserve
or explicitly expose `ETag` to the browser. Backend CORS tests alone do not prove
the deployed path. Verify a real public preflight plus browser-visible validators
at release time; PtS's first publication exposed an older gateway allow-list that
blocked its otherwise valid API behavior. Keep the gateway change restricted to
eligible application JSON routes and preserve private-file CORS/cache policy.

Scaffold impact: the helper is available for an explicitly selected proven consumer;
no generator/schema flag, generated runtime policy or default persistence was added.
Shared UI impact: stable status/spinner guidance only; PtS's compact layout and summary
remain local. Agent context and accepted ADRs are unchanged. New consumers must prove
route eligibility, authority invalidation and conditional network behavior themselves.
