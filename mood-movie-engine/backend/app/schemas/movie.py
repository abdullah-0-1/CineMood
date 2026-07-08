"""
Pydantic schemas for movie-related API responses.
Used by TMDBService output and the /movies and /mood routes.
"""
from typing import Optional

from pydantic import BaseModel


class MovieItem(BaseModel):
    """
    A single movie object returned in the mood analysis feed or trending list.
    All fields map directly to TMDB API response fields.
    """
    tmdb_id: int
    title: str
    year: str
    overview: str
    poster_path: Optional[str] = None   # Full URL like https://image.tmdb.org/t/p/w500/...
    backdrop_path: Optional[str] = None
    trailer_url: Optional[str] = None   # YouTube embed URL
    rating: float
    genres: list[str] = []


class MovieDetailResponse(BaseModel):
    """
    Full movie detail response for the MovieDetailPage.
    Includes cast members fetched from TMDB credits.
    """
    tmdb_id: int
    title: str
    year: str
    overview: str
    tagline: Optional[str] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    trailer_url: Optional[str] = None
    rating: float
    vote_count: int
    runtime: Optional[int] = None       # In minutes
    genres: list[str] = []
    director: Optional[str] = None
    cast: list[dict] = []               # [{name, character, profile_path}, ...]
