"""Pikgrow — Application FastAPI principale"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.core.config import settings
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.graines import router as graines_router
from app.api.v1.endpoints.cultures import router as cultures_router
from app.api.v1.endpoints.extractions import router as extractions_router, dashboard_router

# Import tous les modèles pour que SQLAlchemy les connaisse
import app.models.models  # noqa


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Créer les tables au démarrage (en dev — en prod utiliser Alembic)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Pikgrow API",
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ─── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.ENVIRONMENT == "development" else [
        f"https://{settings.DOMAIN}" if hasattr(settings, 'DOMAIN') else "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── ROUTERS ──────────────────────────────────────────────────────────────────
PREFIX = "/api/v1"

app.include_router(auth_router,        prefix=PREFIX)
app.include_router(graines_router,     prefix=PREFIX)
app.include_router(cultures_router,    prefix=PREFIX)
app.include_router(extractions_router, prefix=PREFIX)
app.include_router(dashboard_router,   prefix=PREFIX)

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}
