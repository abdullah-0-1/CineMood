"""
FastAPI application entry point for the Mood Movie Engine.
Registers all routers, configures CORS for the React frontend,
and initializes the database tables on startup.

Startup sequence:
  1. PostgreSQL tables created (safe, idempotent)
  2. HuggingFace emotion model warmed up (loads from local cache)
"""
import logging

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, mood, movies, preferences
from app.db.postgres import Base, engine
# Import ALL models so SQLAlchemy creates their tables on startup
from app.models import user, session, cache, user_preference  # noqa: F401

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs startup tasks before accepting traffic, and cleanup on shutdown."""
    # 1. Create all PostgreSQL tables (idempotent)
    Base.metadata.create_all(bind=engine)
    logger.info("[Startup] PostgreSQL tables verified/created.")

    # 2. Warm up HuggingFace model from local cache (blocks until ready)
    try:
        from app.services.huggingface_service import HuggingFaceService
        HuggingFaceService._get_classifier()
        logger.info("[Startup] Emotion model warmed up and ready.")
    except Exception as e:
        logger.warning(
            f"[Startup] Emotion model could not be loaded: {e}. "
            "Run scripts/download_model.py first! "
            "The /mood/analyze endpoint will fall back to neutral."
        )

    yield  # Server now accepting requests

    logger.info("[Shutdown] Mood Movie Engine shutting down.")


app = FastAPI(
    title="Mood Movie Engine API",
    description="AI-powered mood-based movie recommendation engine backend.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the React Vite dev server on port 5173
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router,        prefix="/auth",        tags=["Authentication"])
app.include_router(mood.router,        prefix="/mood",        tags=["Mood Analysis"])
app.include_router(movies.router,      prefix="/movies",      tags=["Movies"])
app.include_router(preferences.router, prefix="/preferences", tags=["User Preferences"])


@app.get("/health", tags=["Health"])
def health_check():
    """Quick health check. Returns model_loaded status."""
    from app.services.huggingface_service import HuggingFaceService
    return {
        "status": "ok",
        "message": "Mood Movie Engine API is running.",
        "model_loaded": HuggingFaceService._classifier is not None,
    }
