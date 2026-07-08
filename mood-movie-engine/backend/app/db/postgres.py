"""
PostgreSQL connection module for the Mood Movie Engine.
Uses SQLAlchemy to manage the connection pool and session lifecycle.
Provides:
  - Base: DeclarativeBase for all ORM models to inherit from
  - engine: The SQLAlchemy engine connected to PostgreSQL
  - get_db: FastAPI dependency that yields a scoped session per request
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# Create the engine — psycopg2 is the sync driver
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,   # Reconnect on stale connections
    echo=False,           # Set True temporarily to debug SQL queries
)

# Session factory — each request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass


def get_db():
    """
    FastAPI dependency: yields a database session for a single request,
    then closes it when the request is complete — even on errors.

    Usage:
        @router.post("/something")
        def endpoint(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
