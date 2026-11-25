# Build from the isolated context produced by package_runtime.py.
FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e AS verified
COPY binding/ /context/binding/
COPY runtime-bundle/ /context/runtime-bundle/
RUN ["/usr/local/bin/python3", "-I", "-B", "/context/binding/deployment/verify_runtime.py", "--root", "/context/binding", "--context", "/context"]

FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e
COPY --from=verified /context/runtime-bundle/python/ /opt/python/
COPY --from=verified /context/runtime-bundle/site-packages/ /opt/site-packages/
COPY --from=verified /context/runtime-bundle/owner-code/ /srv/
ENV PATH=/opt/python/bin:$PATH PYTHONPATH=/opt/site-packages PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
USER 65532:65532
RUN ["/opt/python/bin/python3.15", "-B", "-P", "-c", "import sys; sys.path.insert(0, '/srv/api'); import release_entry, uvicorn; from psycopg import pq; assert sys.base_prefix == '/opt/python' and pq.__impl__ == 'binary'"]
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=2s --start-period=10s --retries=4 CMD ["/opt/python/bin/python3.15", "-c", "import urllib.request; urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:8000/health', timeout=1).close()"]
CMD ["/opt/python/bin/python3.15", "-m", "uvicorn", "release_entry:create_app", "--app-dir", "/srv/api", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "critical", "--timeout-graceful-shutdown", "20"]
