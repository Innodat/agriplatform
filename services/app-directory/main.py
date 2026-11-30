"""
services/app-directory/main.py — App Directory FastAPI service.

Run locally:
    cd services/app-directory
    uvicorn main:app --reload --port 8001

OpenAPI docs:
    http://localhost:8001/docs
"""
import asyncio
from fastapi import FastAPI, Request
import discovery
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from config import settings
from catalog import APP_CATALOG
from urllib.parse import urlsplit
from routers import apps as apps_router

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="App Directory API",
    description="Cross-app entitlement and discovery service. Returns the apps a user can access.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys([
        *settings.cors_origins,
        *[f"{urlsplit(entry.url).scheme}://{urlsplit(entry.url).netloc}"
          for entry in APP_CATALOG if entry.id == 'pts' and entry.enabled],
    ])),
    allow_credentials=True,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)

# ── Error handlers ────────────────────────────────────────────────────────────

@app.middleware("http")
async def private_bounded_request(request, call_next):
    try:
        async with asyncio.timeout(discovery.REQUEST_SECONDS):
            response=await call_next(request)
    except TimeoutError:
        response=discovery.error_response(503,'authorization_unavailable')
    response.headers['Cache-Control']='private, no-store'
    return response

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    return discovery.error_response(exc.status_code,'not_found' if exc.status_code==404 else 'request_failed')

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return discovery.error_response(422,'validation_failed')

@app.exception_handler(Exception)
async def unhandled_exception_handler(request, exc):
    return discovery.error_response(500,'internal_error')

# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health", tags=["system"])
async def health():
    """Liveness probe."""
    return {"status": "ok", "env": settings.app_env, "service": "app-directory"}


@app.get("/", tags=["system"])
async def root():
    return {"message": "App Directory API", "docs": "/docs"}

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(apps_router.router, prefix="/api")
