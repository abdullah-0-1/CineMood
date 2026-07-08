"""
Pydantic schemas for the mood analysis endpoint.
Defines request and response shapes for POST /mood/analyze.
"""
from typing import Optional

from pydantic import BaseModel, field_validator

from app.schemas.movie import MovieItem


class MoodAnalyzeRequest(BaseModel):
    """Request body for POST /mood/analyze."""
    text: str
    attempt: int = 1          # kept for compatibility
    seen_ids: list[int] = []  # TMDB IDs already shown — backend skips these for variety

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Mood text cannot be empty.")
        if len(v) > 500:
            raise ValueError("Mood text must be 500 characters or fewer.")
        return v.strip()


class MoodAnalyzeResponse(BaseModel):
    """
    Response body for POST /mood/analyze.
    Contains the detected emotion, mapped genre tags, and the movie feed.
    The 'fallback' flag is True when the HuggingFace model timed out and
    the system used the default neutral emotion instead.
    """
    emotion: str                        # Dominant emotion label e.g. "anger"
    confidence: float                   # Confidence score 0.0–1.0
    emotion_scores: dict                # Full dict e.g. {"anger": 0.87, "joy": 0.05}
    genre_tags: list[str]               # Mapped tags e.g. ["thriller", "action"]
    movies: list[MovieItem]             # Up to 15 movie objects
    fallback: bool = False              # True = HuggingFace timed out, used defaults
    fallback_message: Optional[str] = None
