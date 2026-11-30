# Loop2 edge verification notes

L2-E1: root traced ManagedStream.__call__, ManagedHead.__call__ and chunks. The
chunks timeout context ends on generator exhaustion before Starlette sends the final
empty body; ManagedHead has no deadline context. Therefore response sends can retain
permits past the existing total deadline. Focused failing-first regression is required.

L2-E2: context-free reviewer ran actual main.create_app/BaseHTTPMiddleware with fake
Repository get/observe, actual owned_api.run_in_threadpool and HEAD bytes ASGI2.4.
The outer send raised OSError on http.response.body. Outside sandbox (no SQL/network),
observed events were [read_requested, read_started], CAPACITY.active=0 and cancelled
transfer diagnostic. The middleware cancelled its child; terminal audit dispatch hit
an AnyIO cancellation checkpoint. An immediate threadpool stub hid the defect.
Root read callers, actual threadpool use and unshielded cleanup, confirming this path.
The regression must retain actual middleware/threadpool and require read_failed.

No files were mutated by reviewer. Both findings individually triaged medium/patch
in the spec; they are separate root causes. Native source/image evidence must be
requalified after runtime patches.
