"""
VEYRAL Platform — FastAPI Application Entry Point

Starts the API server, initialises the database, and registers all route modules.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from backend.config import settings
from backend.models.database import init_db
from backend.routes import (
    ai_coach,
    analysis,
    auth,
    intelligence,
    scripts,
    trends,
    veyral,
    video_editor,
    videos,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup → yield → shutdown."""
    print("Starting VEYRAL API...")
    init_db()
    print("Database ready.")
    yield
    print("Shutting down VEYRAL API.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered short-form video intelligence platform",
    lifespan=lifespan,
)


# ── Security Headers ──────────────────────────────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ───────────────────────────────────────────────────────────────────
_prefix = settings.API_V1_PREFIX

app.include_router(auth.router,         prefix=_prefix)
app.include_router(videos.router,       prefix=_prefix)
app.include_router(analysis.router,     prefix=_prefix)
app.include_router(video_editor.router, prefix=_prefix)
app.include_router(trends.router,       prefix=_prefix)
app.include_router(veyral.router,       prefix=_prefix)
app.include_router(scripts.router,      prefix=_prefix)
app.include_router(intelligence.router, prefix=_prefix)
app.include_router(ai_coach.router,     prefix=_prefix)


# ── Health Endpoints ──────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
