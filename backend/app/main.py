"""VEDIC AI – FastAPI Application Entrypoint."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, SessionLocal, engine
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.routes import (
    admin_routes,
    ai_routes,
    astro_routes,
    auth_routes,
    kundli_routes,
    profile_routes,
)
from app.services.logging_service import seed_defaults
from config.settings import get_settings

settings = get_settings()

FRONTEND_DIST_DIR = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
FRONTEND_INDEX_HTML = FRONTEND_DIST_DIR / "index.html"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_defaults(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Real Vedic Astrology Engine, Multilingual Banglish AI Astrologer, Panchang, Matching & Admin API",
    lifespan=lifespan,
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    RateLimitMiddleware,
    general_limit=settings.RATE_LIMIT_PER_MINUTE,
    auth_limit=settings.AUTH_RATE_LIMIT_PER_MINUTE,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(profile_routes.router)
app.include_router(astro_routes.router)
app.include_router(kundli_routes.router)
app.include_router(ai_routes.router)
app.include_router(admin_routes.router)


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }


if FRONTEND_INDEX_HTML.is_file():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/", include_in_schema=False)
    def serve_frontend_root():
        return FileResponse(str(FRONTEND_INDEX_HTML))

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend_spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        dist_root = FRONTEND_DIST_DIR.resolve()
        candidate = (dist_root / full_path).resolve()
        if candidate.is_relative_to(dist_root) and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_INDEX_HTML))
else:
    @app.get("/", include_in_schema=False)
    def api_root():
        return {
            "status": "ok",
            "service": settings.APP_NAME,
            "docs": "/docs",
            "health": "/health",
            "frontend_url": settings.FRONTEND_URL,
            "note": "Build frontend (`npm --prefix frontend run build`) to serve the web UI directly from this port, or open FRONTEND_URL.",
        }
