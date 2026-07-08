"""
SQLAlchemy ORM model for the user_preferences table.
Tracks per-user LIKE and WATCHLIST actions on movies.

Each row represents one user's interaction with one movie.
The unique constraint on (user_id, tmdb_id, action) makes it a toggle:
  - INSERT on first click → liked
  - DELETE on second click → unliked
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, UniqueConstraint

from app.db.postgres import Base


class UserPreference(Base):
    """
    Stores user LIKE and WATCHLIST preferences per movie.

    Attributes:
        id:         Auto-incrementing primary key.
        user_id:    Foreign key reference to users.id.
        tmdb_id:    The TMDB movie ID the user interacted with.
        action:     Either 'LIKE' or 'WATCHLIST'.
        created_at: When the preference was set.
    """
    __tablename__ = "user_preferences"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, nullable=False, index=True)
    tmdb_id    = Column(Integer, nullable=False, index=True)
    action     = Column(String(20), nullable=False)   # 'LIKE' | 'WATCHLIST'
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("user_id", "tmdb_id", "action", name="uq_user_movie_action"),
    )

    def __repr__(self) -> str:
        return f"<UserPreference user={self.user_id} tmdb={self.tmdb_id} action={self.action}>"
