# CONTENT-READ loop 1 — edge review evidence

Context-free review of the exact375,519-byte diff; claims were read after tracing.
[Raw findings](e1-content-read-loop-1-edge-findings.json) remain **untriaged** until
all three review layers report. Suggested guard snippets are reviewer proposals,
not existing source or accepted repair decisions.

The reviewer reproduced actual ASGI/client behavior: GET not-ready returns
`ContentError(409, 'content.not_ready')`; HEAD returns
`ContentError(409, 'content.invalid_response')` because its error body is empty.
It also confirmed HEAD read_completed occurs before the response is sent. Its
credential-free local probe was `/tmp/content-edge-head-probe.py`; root retains a
copy under private loop1 custody. No repository source or native fixture was mutated.
A separate streaming/middleware cancellation concern was checked and not filed.
