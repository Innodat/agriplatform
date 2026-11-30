# CONTENT-READ loop 1 — blind review

Context-free review of `/tmp/e1-content-read-review-loop-1-20261027.diff`,375,519bytes.
All rows below are the reviewer's findings, **untriaged**. The verification layer is
pending; BMAD requires all layers before classification or repairs.

- `services/content-service/streaming.py:142–145` records successful HEAD completion before sending the response. `cleanup(True)` emits `read_completed` and a completed transfer diagnostic inside `prepare()`. If the subsequent response send fails or the caller disconnects, no `read_failed` replaces that false completion. Reproduced with the owner environment: events already contain `read_completed` before invoking the response; an injected `OSError` during send leaves them unchanged. Defer HEAD completion until its terminal ASGI send succeeds.
- `services/content-service/main.py:48` registers canonical error handling only for FastAPI’s `HTTPException` subclass. Router-generated failures raise Starlette’s base exception and bypass it, violating the v2 machine-readable error contract. Actual ASGI requests returned `404 {"detail":"Not Found"}` for `/v2/unknown` and `405 {"detail":"Method Not Allowed"}` for `PUT /v2/objects/{uuid}`, without `error_id` or typed details. Register the handler for Starlette’s exception base and preserve relevant headers such as `Allow`.
