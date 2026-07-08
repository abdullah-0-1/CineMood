"""
Central configuration module for the Mood Movie Engine backend.
Reads all settings from the .env file using Pydantic Settings.
Every other module imports `settings` from here — never hardcode values elsewhere.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    # PostgreSQL
    DATABASE_URL: str

    # Neo4j Graph Database
    NEO4J_URI: str
    NEO4J_USER: str
    NEO4J_PASSWORD: str

    # External APIs
    HF_API_KEY: str        # Hugging Face (used for authenticated model downloads)
    TMDB_API_KEY: str      # The Movie Database API
    GEMINI_API_KEY: str    # Google Gemini (fallback movie title generation)
    KINOCHECK_API_KEY: str # KinoCheck — curated clips/trailers for Reels & Discover

    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24 hours

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Single shared instance — import this everywhere
settings = Settings()
