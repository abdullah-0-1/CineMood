"""
SQLAlchemy ORM model for the tmdb_cache table.
Caches TMDB API responses in PostgreSQL to avoid redundant external calls.
TTL is 6 hours — after that the cache entry is treated as stale and refreshed.
Design trade-off documented in Assignment 3: simpler than Redis but sufficient
for the project scope.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.db.postgres import Base


class TMDBCache(Base):
    """
    A single cached TMDB API response.

    Attributes:
        id: Auto-incrementing primary key.
        cache_key: Unique string key identifying this cache entry
                   (e.g. "genres_35_16_page1", "trailer_550", "detail_550").
        response_data: JSON-serialized response from TMDB stored as Text.
        cached_at: When this entry was written (UTC).
        expires_at: When this entry expires (cached_at + 6 hours).
    """
    __tablename__ = "tmdb_cache"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(255), unique=True, nullable=False, index=True)
    response_data = Column(Text, nullable=False)  # JSON string
    cached_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    expires_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<TMDBCache key={self.cache_key!r} expires={self.expires_at}>"
