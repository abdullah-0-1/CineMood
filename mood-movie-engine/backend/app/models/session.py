"""
SQLAlchemy ORM model for the user_sessions table.
Records each mood analysis session — what the user typed, what emotion was detected,
and what genre tags the DecompressionEngine mapped it to.
Maps directly to the UserSession class in the UML class diagram (Assignment 3).
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB

from app.db.postgres import Base


class UserSession(Base):
    """
    Represents a single mood analysis session for a user.

    Attributes:
        id: Auto-incrementing primary key.
        user_id: Foreign key to users table. Cascades on delete.
        mood_input: The raw text the user typed into the Mood Matcher.
        detected_emotion: The dominant emotion label (e.g. 'anger', 'joy').
        emotion_scores: Full dict of all emotion scores from HuggingFaceService.
        genre_tags: List of genre tag strings from DecompressionEngine.
        created_at: When this session was created (UTC).
    """
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    mood_input = Column(Text, nullable=False)
    detected_emotion = Column(String(50), nullable=True)
    emotion_scores = Column(JSONB, nullable=True)   # e.g. {"joy": 0.87, "anger": 0.05}
    genre_tags = Column(JSONB, nullable=True)        # e.g. ["comedy", "animation"]
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def __repr__(self) -> str:
        return f"<UserSession id={self.id} user_id={self.user_id} emotion={self.detected_emotion!r}>"
