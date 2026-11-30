# CONTENT-READ loop2 verification review — raw findings

Context-free reviewer read the frozen scoped diff and verification-gap instructions.
No triage in this artifact.

### Provider identity rejection is unverified at the byte-read boundary

- Changed surface: services/content-service/streaming.py:171 rejects mismatched provider ETag, version and Content-Range before returning bytes.
- Impacted consumer: GET /v2/objects/{identity}/bytes via owned_api.py:92.
- Regression gap: test_review_repairs.py:146 supplies matching headers/provider_version=None; :174 checks outgoing signing without passing response through prepare. qualify_transport.py:143 uses correct responses. Repository-wide Python searches for open_fixed_async, streaming imports and content_provider_identity/content_provider_range found no additional rejection tests; reviewer read transport, diagnostics, HEAD and provider tests.
- Missing verification: wrong ETag, wrong/missing selected version or incorrect Content-Range must return canonical503 before binary output, close upstream and release capacity.
- Demonstration: reviewer removed all three checks in memory without changing files. All58 tests in test_streaming.py, test_review_repairs.py, test_head_errors.py and test_diagnostics.py still passed.
- Consequence: unexpected provider representation/interval may pass under persisted content identity; ranges skip whole-object SHA256 verification.
- Filed disposition: patch — parameterized mismatch cases through prepare and actual ASGI response;503/no binary bytes/upstream closure/recovered capacity.
