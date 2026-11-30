# ADR-0066: Composed Form-Opening Data

**Status:** Accepted — user direction 2026-11-08; first consuming implementation pending

**Date:** 2026-11-08

**Scope:** Application form-opening HTTP contracts and proven scaffold patterns

## Decision

An application-owned opening operation should supply current form values, editability
and the bounded choices needed for ordinary editing together. Small authorized lists
load on opening. Large searchable or paginated lists, dependent choices and expensive
secondary information are explicit exceptions. Include an authorized saved selection's
availability even when it falls outside the offered page; do not silently replace it.

Compose existing application query/domain logic below HTTP endpoints. Do not call the
application's own HTTP endpoint to reuse it, introduce a universal options service, or
let callers select arbitrary tables/filters. Shared owners remain HTTP boundaries;
applications never read another owner's tables or import its server implementation.
Independent work may run concurrently under a bounded execution. Remove duplicated
preparation and authority work before increasing concurrency. Current scope, identity,
revocation, lifecycle and validation requirements remain binding.

For an initial operation requiring values and choices, prefer one complete response.
If required retrieval fails, return the existing safe typed failure and let Retry repeat
the opening operation. Do not introduce partial-success states, fallback caches or
additional recovery choreography merely for hypothetical independent failures. Opening
is read-only. Retrying a refresh must not overwrite unsaved input; explicit Review saved
draft retains its deliberate replacement semantics. ADR-0049 still keeps preservation
independent of business setup needed only for later consequential actions. It does not
require a partially successful initial opening response.

An opening response does not grant continuing authority. Subsequent actions apply their
current authorization and domain checks under ADR-0019/0021/0044. No positive authority
cache, token-expiry revocation delay or cross-request observation reuse is introduced.

## First consumer and limits

Leave's existing draft and choice endpoints are in the same FastAPI application and
use its database. The first consumer will compose its draft/editor opening, seed the
initial options, and retain the existing paginated/refresh endpoint. Its concrete wire
contract, failures, input/default provenance and actual tests remain Leave-owned.
Access capability batching, People observation changes and HTTP/database pooling remain
separate implementation candidates; this decision does not authorize new privileges or
specify those contracts. No latency improvement or qualification is implied by this ADR.

## Delivery impacts

- Scaffold: prove the convention with Leave, preserve predecessor compositions and owner
  seeds, then promote an opt-in pattern and its tests/documentation in that delivery.
- Shared UI: consume initial options without a mount-triggered dependency waterfall;
  promote neutral behavior only where demonstrated. No generic runtime form engine.
- Agent context: this ADR is the canonical rule; existing ownership and saving rules apply.
- Documentation: application contracts declare required opening data and exceptions.
- Verification: prove initial request counts, all-or-failure/Retry, selected and obsolete
  values, current access, stale scoped responses, preserved edits and save independence.
  Measure actual click-to-editable separately from automation completion; retain existing
  performance criteria and distinguish short screens from full qualification.

## References

- [Application API boundary](0001-fastapi-openapi-api-boundary.md)
- [Scaffold evolution](0007-continuous-scaffold-evolution.md)
- [Short transactions](0022-short-transactions-and-external-service-calls.md)
- [Lightweight preservation](0049-lightweight-draft-preservation-and-compatibility.md)
- [Structured scaffold inputs](0059-schema-validated-scaffold-configuration.md)
- [Leave opening contract](../../../../apps/leave/docs/architecture/contracts/e1-editor-opening.md)
