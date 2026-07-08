# AI-Powered Mood-Based Movie Recommendation Engine
## Complete Implementation Plan — 0 to 100

**Project:** AI Powered Mood Based Movie Recommendation Engine  
**Team:** Muhammad Abdullah Shafique (BSAI-24060) · Hamza Zeeshan (BSAI-24022)  
**Architecture:** Layered (N-Tier) — Presentation → Application → Service → Data  
**Stack:** React · FastAPI · Hugging Face Transformers · Gemini API · TMDB API · PostgreSQL · Neo4j · JWT

---

## Overview & Guiding Principles

Before a single line of code is written, keep these rules front-of-mind at all times:

- **Layer discipline:** Each layer only talks to the one directly below it. The frontend never touches the database. The application layer never skips the service layer.
- **No scope creep:** Only build what is in the SRS. Every hour spent on an unspecified feature is an hour stolen from polish and testing.
- **Commit early and often:** Small, meaningful commits with clear messages. Never sit on a day's work without pushing.
- **Comments and docstrings everywhere:** Graders will read the code. Every function, class, and module needs a docstring.
- **Test as you build:** Do not leave testing to the last week. Every module gets a quick smoke test the day it is written.

---

## Phase 0 — Project Setup & Environment Configuration

This phase is the foundation. Rushing it causes pain later. Spend real time here.

### Step 0.1 — Repository & Project Structure

Create a GitHub repository immediately. Use the following folder structure and commit it as the first commit so both team members are aligned from day one.

```
mood-movie-engine/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py          # /auth/register, /auth/login
│   │   │   │   ├── mood.py          # /mood/analyze  (protected)
│   │   │   │   └── movies.py        # /movies/{id}, /movies/trending (public)
│   │   ├── core/
│   │   │   ├── config.py            # Environment variables (Pydantic Settings)
│   │   │   ├── security.py          # JWT creation and validation
│   │   │   └── dependencies.py      # FastAPI dependency injectors (get_current_user, etc.)
│   │   ├── services/
│   │   │   ├── huggingface_service.py   # HuggingFaceService class
│   │   │   ├── decompression_engine.py  # DecompressionEngine class
│   │   │   ├── graph_service.py         # GraphService class (Neo4j)
│   │   │   ├── tmdb_service.py          # TMDBService class
│   │   │   └── auth_service.py          # AuthService class
│   │   ├── models/
│   │   │   ├── user.py              # SQLAlchemy ORM User model
│   │   │   ├── session.py           # UserSession ORM model
│   │   │   └── cache.py             # TMDBCache ORM model
│   │   ├── schemas/
│   │   │   ├── user.py              # Pydantic request/response schemas for users
│   │   │   ├── mood.py              # Pydantic schemas for mood analysis
│   │   │   └── movie.py             # Pydantic schemas for movie objects
│   │   └── db/
│   │       ├── postgres.py          # SQLAlchemy engine and session factory
│   │       └── neo4j.py             # Neo4j driver singleton
│   ├── alembic/                     # Database migrations
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_mood.py
│   │   ├── test_tmdb.py
│   │   └── test_graph.py
│   ├── requirements.txt
│   ├── .env.example
│   └── alembic.ini
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── api/
│   │   │   └── client.js            # Axios instance with JWT interceptor
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.jsx
│   │   │   │   └── Footer.jsx
│   │   │   ├── dashboard/
│   │   │   │   ├── MovieCard.jsx
│   │   │   │   ├── MovieGrid.jsx
│   │   │   │   └── TrendingSection.jsx
│   │   │   ├── mood/
│   │   │   │   ├── MoodInputModal.jsx   # The text input overlay
│   │   │   │   └── MoodPlayer.jsx       # The vertical swipeable trailer feed
│   │   │   ├── movie/
│   │   │   │   ├── MovieDetailPage.jsx
│   │   │   │   ├── CastGrid.jsx
│   │   │   │   └── TrailerCard.jsx
│   │   │   └── auth/
│   │   │       ├── LoginForm.jsx
│   │   │       └── RegisterForm.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx      # Global JWT/user state
│   │   ├── hooks/
│   │   │   ├── useMoodPlayer.js     # Lazy loading + prefetch logic
│   │   │   └── useAuth.js
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   └── MovieDetail.jsx
│   │   └── styles/
│   │       └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── scripts/
│   └── seed_neo4j.py                # One-time script to populate the Neo4j graph
│
├── .gitignore
└── README.md
```

### Step 0.2 — Environment Variables

Create a `.env` file in `/backend/` (and a `.env.example` with blank values to commit to the repo). Never commit the real `.env`.

```env
# Backend .env  — NEVER commit this file. Use .env.example with blank values.
DATABASE_URL=postgresql://user:password@localhost:5432/moodmovie
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password
HF_API_KEY=your_huggingface_api_key_here
TMDB_API_KEY=your_tmdb_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
JWT_SECRET_KEY=a_very_long_random_secret_string_change_this
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
```

> **IMPORTANT:** Your actual API keys from the notebook demo are for **local/Colab use only**. Do NOT paste them into any file that touches the GitHub repo — not even in comments. Rotate them if they were already pushed.

### Step 0.3 — Install Dependencies

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install fastapi uvicorn[standard] sqlalchemy asyncpg alembic psycopg2-binary \
            python-jose[cryptography] passlib[bcrypt] python-multipart httpx \
            transformers torch requests google-genai pydantic-settings neo4j pytest httpx
pip freeze > requirements.txt
```

**Frontend:**
```bash
cd frontend
npm create vite@latest . -- --template react
npm install axios react-router-dom
```

### Step 0.4 — Local Services Setup

Install and start the following services locally:

- **PostgreSQL:** Install locally. Create a database named `moodmovie`. Create a user with full permissions on that database.
- **Neo4j:** Download Neo4j Desktop (free). Create a local database, set a password, and start it. The default Bolt port is `7687`.
- Confirm both services are reachable before writing any application code.

### Step 0.5 — Core Config Module

**File:** `backend/app/core/config.py`

This file is referenced by every service and must exist before anything else runs.

```python
"""Central configuration using Pydantic Settings. Reads all values from the .env file."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    NEO4J_URI: str
    NEO4J_USER: str
    NEO4J_PASSWORD: str
    HF_API_KEY: str
    TMDB_API_KEY: str
    GEMINI_API_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    class Config:
        env_file = ".env"

settings = Settings()
```

### Step 0.6 — Initialize Alembic (Database Migrations)

```bash
cd backend
alembic init alembic
```

Edit `alembic.ini` to point `sqlalchemy.url` to your `DATABASE_URL`. Edit `alembic/env.py` to import your SQLAlchemy `Base` and models so Alembic can detect schema changes automatically.

---

## Phase 1 — Data Layer (Databases)

Build the data layer first. Every other layer depends on it.

### Step 1.1 — PostgreSQL Schema Design

Define three SQLAlchemy ORM models in `backend/app/models/`.

**`user.py`** — stores user credentials and profile info:
```
Table: users
  id            SERIAL PRIMARY KEY
  username      VARCHAR(50) UNIQUE NOT NULL
  email         VARCHAR(100) UNIQUE NOT NULL
  hashed_password VARCHAR(255) NOT NULL
  created_at    TIMESTAMP DEFAULT NOW()
```

**`session.py`** — stores mood history per user (maps to the `UserSession` class in your UML):
```
Table: user_sessions
  id            SERIAL PRIMARY KEY
  user_id       INTEGER REFERENCES users(id) ON DELETE CASCADE
  mood_input    TEXT NOT NULL          -- the raw text the user typed
  detected_emotion VARCHAR(50)         -- e.g. "stress", "joy"
  emotion_scores JSONB                 -- full dict from HF model
  genre_tags    TEXT[]                 -- mapped tags from DecompressionEngine
  created_at    TIMESTAMP DEFAULT NOW()
```

**`cache.py`** — caches TMDB API responses to avoid repeated external calls:
```
Table: tmdb_cache
  id            SERIAL PRIMARY KEY
  cache_key     VARCHAR(255) UNIQUE NOT NULL   -- e.g. "comedy_lighthearted_page1"
  response_data JSONB NOT NULL
  cached_at     TIMESTAMP DEFAULT NOW()
  expires_at    TIMESTAMP                      -- set to cached_at + 6 hours
```

After defining all models, generate and run the first migration:
```bash
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

### Step 1.2 — Neo4j Graph Schema Design

The Neo4j graph stores the interconnected movie relationship data. This is a separate concern from PostgreSQL — do not mix them.

**Node types:**
- `(:Movie {tmdb_id: int, title: str, year: int, overview: str, poster_path: str})`
- `(:Genre {name: str, tmdb_id: int})`
- `(:Actor {name: str, tmdb_id: int})`
- `(:Director {name: str, tmdb_id: int})`

**Relationship types:**
- `(:Movie)-[:BELONGS_TO]->(:Genre)`
- `(:Movie)-[:FEATURES]->(:Actor)`
- `(:Movie)-[:DIRECTED_BY]->(:Director)`

**Create uniqueness constraints** (run once in Neo4j Browser):
```cypher
CREATE CONSTRAINT FOR (m:Movie) REQUIRE m.tmdb_id IS UNIQUE;
CREATE CONSTRAINT FOR (g:Genre) REQUIRE g.name IS UNIQUE;
CREATE CONSTRAINT FOR (a:Actor) REQUIRE a.tmdb_id IS UNIQUE;
CREATE CONSTRAINT FOR (d:Director) REQUIRE d.tmdb_id IS UNIQUE;
```

### Step 1.3 — Neo4j Seeding Script

Write `scripts/seed_neo4j.py`. This script makes calls to the TMDB API to fetch popular/top-rated movies across key genres, then populates the graph with nodes and relationships. Target at least 200–300 movies across all emotion-mapped genres (comedy, action, drama, thriller, adventure, lighthearted, mystery, feel-good, uplifting).

The script should:
1. Fetch movies from TMDB `/discover/movie` endpoint filtered by genre ID.
2. For each movie, fetch its full credits from `/movie/{id}/credits`.
3. Create `Movie`, `Genre`, `Actor`, and `Director` nodes in Neo4j.
4. Draw `BELONGS_TO`, `FEATURES`, and `DIRECTED_BY` relationships.
5. Be idempotent — running it twice should not create duplicates (use `MERGE` in Cypher, not `CREATE`).

Run this script once after Neo4j is set up. This is what gives the recommendation engine its data to traverse.

### Step 1.4 — Database Connection Modules

**`backend/app/db/postgres.py`:**
```python
"""PostgreSQL connection via SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    """FastAPI dependency: yields a DB session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**`backend/app/db/neo4j.py`:**
```python
"""Neo4j driver singleton."""
from neo4j import GraphDatabase
from app.core.config import settings

class Neo4jDriver:
    _driver = None

    @classmethod
    def get_driver(cls):
        if cls._driver is None:
            cls._driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
        return cls._driver

    @classmethod
    def close(cls):
        if cls._driver:
            cls._driver.close()
```

---

## Phase 2 — Backend Service Layer

Implement each service class as a standalone, independently testable module. These classes have no knowledge of HTTP — they are pure business logic.

### Step 2.1 — HuggingFaceService

**File:** `backend/app/services/huggingface_service.py`

This service wraps the Hugging Face emotion classification. Based on the notebook demo, the project already has a working implementation using `j-hartmann/emotion-english-distilroberta-base`. Adapt it here as a class.

```python
"""
HuggingFaceService: Wraps the Hugging Face emotion classification pipeline.
Handles timeout and fallback gracefully per FR-01 and the SRS alternate flow.
"""
import time
from transformers import pipeline

class HuggingFaceService:
    _classifier = None  # Lazy-loaded singleton — model loading is slow

    @classmethod
    def _get_classifier(cls):
        """Load the model once and reuse it."""
        if cls._classifier is None:
            cls._classifier = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None
            )
        return cls._classifier

    def classify_emotion(self, text: str, timeout_seconds: int = 3) -> dict:
        """
        Classifies the dominant emotion in the given text.
        Returns a dict of {emotion_label: confidence_score}.
        Falls back to {chill: 1.0} on timeout or error.
        """
        start = time.time()
        try:
            classifier = self._get_classifier()
            results = classifier(text)
            if time.time() - start > timeout_seconds:
                return self.handle_fallback()
            # results[0] is a list of {label, score} dicts
            return {item["label"]: round(item["score"], 4) for item in results[0]}
        except Exception as e:
            print(f"[HuggingFaceService] Error: {e}")
            return self.handle_fallback()

    def handle_fallback(self) -> dict:
        """Returns a safe default emotion state when the model is unavailable."""
        return {"neutral": 1.0}
```

**Important note:** Loading the transformer model takes several seconds. The `_get_classifier()` singleton pattern ensures this only happens once when the server starts, not on every request.

### Step 2.2 — DecompressionEngine

**File:** `backend/app/services/decompression_engine.py`

This is pure Python logic — no external calls. It maps emotion labels to TMDB genre/mood tag strings that will be used to query Neo4j and TMDB.

```python
"""
DecompressionEngine: Maps raw emotion scores from HuggingFaceService
to TMDB genre/mood tag strings. Implements the decompression logic from FR-02.
No external dependencies — pure business logic.
"""

# TMDB Genre IDs for reference (used in TMDB API calls)
TMDB_GENRE_MAP = {
    "comedy":     35,
    "adventure":  12,
    "action":     28,
    "thriller":   53,
    "mystery":    9648,
    "drama":      18,
    "animation":  16,
    "family":     10751,
    "romance":    10749,
}

EMOTION_TO_TAGS = {
    "joy":      ["adventure", "action", "comedy"],
    "sadness":  ["drama", "romance", "animation"],   # uplifting content
    "anger":    ["thriller", "action", "mystery"],
    "fear":     ["animation", "family", "comedy"],   # comforting content
    "disgust":  ["comedy", "animation", "family"],
    "surprise": ["adventure", "mystery", "thriller"],
    "neutral":  ["drama", "adventure", "comedy"],
    # Decompression mapping — stress/fatigue → lighthearted (FR-02)
    "stress":   ["comedy", "animation", "family"],
    "fatigue":  ["comedy", "animation", "family"],
    "chill":    ["drama", "romance", "adventure"],
}

class DecompressionEngine:
    def map_to_tags(self, emotion_dict: dict) -> list[str]:
        """
        Finds the dominant emotion and returns a list of genre tag strings.
        Applies decompression logic: stress/fatigue maps to lighthearted content.
        """
        if not emotion_dict:
            return self.get_fallback_tags()

        dominant = max(emotion_dict, key=emotion_dict.get)

        # Normalize label to lowercase and map to our internal emotion set
        dominant_lower = dominant.lower()

        # Handle stress/fatigue decompression (FR-02)
        if dominant_lower in ("stress", "fatigue", "fear", "disgust"):
            return ["comedy", "animation", "family"]

        return EMOTION_TO_TAGS.get(dominant_lower, self.get_fallback_tags())

    def get_fallback_tags(self) -> list[str]:
        """Returns safe default tags when emotion mapping fails."""
        return ["drama", "adventure", "comedy"]

    def get_genre_ids(self, tags: list[str]) -> list[int]:
        """Converts string genre tags to TMDB genre ID integers."""
        return [TMDB_GENRE_MAP[tag] for tag in tags if tag in TMDB_GENRE_MAP]
```

### Step 2.3 — GraphService

**File:** `backend/app/services/graph_service.py`

This service queries the Neo4j graph database using Cypher. It receives genre/mood tags and returns a list of TMDB movie IDs.

```python
"""
GraphService: Queries the Neo4j graph database for movie recommendations.
Uses graph traversal (Movie → Genre relationships) to surface non-obvious
recommendations that a flat API filter would miss.
"""
from app.db.neo4j import Neo4jDriver

class GraphService:
    def query_graph(self, tags: list[str], limit_per_tag: int = 10) -> list[int]:
        """
        Traverses the Neo4j graph matching Movie nodes to Genre nodes.
        Returns a deduplicated, ranked list of TMDB movie IDs.
        """
        driver = Neo4jDriver.get_driver()
        results = []

        with driver.session() as session:
            for tag in tags:
                cypher = """
                MATCH (m:Movie)-[:BELONGS_TO]->(g:Genre)
                WHERE toLower(g.name) = toLower($genre_tag)
                RETURN m.tmdb_id AS tmdb_id, m.title AS title
                LIMIT $limit
                """
                records = session.run(cypher, genre_tag=tag, limit=limit_per_tag)
                for record in records:
                    results.append({
                        "tmdb_id": record["tmdb_id"],
                        "title": record["title"],
                    })

        return self._deduplicate_and_rank(results)

    def _deduplicate_and_rank(self, results: list[dict]) -> list[int]:
        """
        Removes duplicates and returns a list of unique TMDB IDs.
        Movies appearing in multiple genre matches are ranked higher.
        """
        seen = {}
        for movie in results:
            tmdb_id = movie["tmdb_id"]
            seen[tmdb_id] = seen.get(tmdb_id, 0) + 1  # count = relevance score

        # Sort by frequency (higher count = appeared in more genre matches = more relevant)
        ranked = sorted(seen.keys(), key=lambda x: seen[x], reverse=True)
        return ranked
```

### [MISSING FEATURE] Graph-Based Watchlist & Like Recommendations

**Note:** Recommending movies based on a user's Watchlist and "Liked" history using Neo4j is a highly valuable graph feature that was omitted from the initial project scope. 

To implement this future extension, the following would be required:
1. **Neo4j Schema Update:** Add `(:User)-[:LIKED]->(:Movie)` and `(:User)-[:WATCHLIST]->(:Movie)` relationships.
2. **API Updates:** Create POST endpoints to allow users to toggle "Like" and "Watchlist" status for movies.
3. **GraphService Update:** Add a Cypher query that traverses the graph to find movies sharing Actors or Directors with movies the user has previously interacted with. Example: `MATCH (u:User)-[:LIKED]->(m1:Movie)-[:FEATURES]->(a:Actor)<-[:FEATURES]-(m2:Movie) RETURN m2`.



### Step 2.4 — TMDBService

**File:** `backend/app/services/tmdb_service.py`

This service wraps all TMDB API calls. It handles fetching movie metadata, trailer URLs, and trending movies. It also checks the PostgreSQL cache before making external API calls.

```python
"""
TMDBService: Wraps all calls to the TMDB API.
Implements caching via the PostgreSQL tmdb_cache table to minimize
redundant external API calls (design trade-off documented in Assignment 3).
"""
import requests
import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.cache import TMDBCache

TMDB_BASE_URL = "https://api.themoviedb.org/3"
CACHE_TTL_HOURS = 6

class TMDBService:
    def __init__(self, db: Session):
        self.db = db
        self.api_key = settings.TMDB_API_KEY

    def fetch_movies(self, genre_ids: list[int], page: int = 1) -> list[dict]:
        """
        Fetches movies from TMDB filtered by genre IDs.
        Checks PostgreSQL cache first; falls back to live API call.
        Returns a list of movie metadata dicts.
        """
        cache_key = f"genres_{'_'.join(map(str, genre_ids))}_page{page}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached

        genre_str = ",".join(map(str, genre_ids))
        url = f"{TMDB_BASE_URL}/discover/movie"
        params = {
            "api_key": self.api_key,
            "with_genres": genre_str,
            "sort_by": "popularity.desc",
            "page": page,
            "language": "en-US",
        }
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        movies = response.json().get("results", [])
        self._save_to_cache(cache_key, movies)
        return movies

    def get_trailer_url(self, movie_id: int) -> str | None:
        """
        Fetches the YouTube trailer embed URL for a given TMDB movie ID.
        Returns the embed URL string, or None if no trailer is found.
        """
        cache_key = f"trailer_{movie_id}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached.get("embed_url")

        url = f"{TMDB_BASE_URL}/movie/{movie_id}/videos"
        params = {"api_key": self.api_key, "language": "en-US"}
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        videos = response.json().get("results", [])

        for video in videos:
            if video.get("type") == "Trailer" and video.get("site") == "YouTube":
                key = video["key"]
                embed_url = f"https://www.youtube.com/embed/{key}?autoplay=1&mute=1"
                self._save_to_cache(cache_key, {"embed_url": embed_url})
                return embed_url

        return None

    def get_movie_detail(self, movie_id: int) -> dict:
        """
        Fetches full movie details including cast from TMDB.
        Used by the MovieDetailPage component.
        """
        cache_key = f"detail_{movie_id}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached

        url = f"{TMDB_BASE_URL}/movie/{movie_id}"
        params = {"api_key": self.api_key, "append_to_response": "credits"}
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        self._save_to_cache(cache_key, data)
        return data

    def get_trending(self) -> list[dict]:
        """Fetches trending movies for the main dashboard."""
        cache_key = "trending_week"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached

        url = f"{TMDB_BASE_URL}/trending/movie/week"
        params = {"api_key": self.api_key}
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        movies = response.json().get("results", [])
        self._save_to_cache(cache_key, movies)
        return movies

    def _get_from_cache(self, cache_key: str):
        """Checks PostgreSQL cache. Returns parsed data or None if expired/missing."""
        entry = self.db.query(TMDBCache).filter(TMDBCache.cache_key == cache_key).first()
        if entry and entry.expires_at > datetime.utcnow():
            return json.loads(entry.response_data)
        return None

    def _save_to_cache(self, cache_key: str, data):
        """Saves API response to PostgreSQL cache with a TTL."""
        existing = self.db.query(TMDBCache).filter(TMDBCache.cache_key == cache_key).first()
        serialized = json.dumps(data)
        expires = datetime.utcnow() + timedelta(hours=CACHE_TTL_HOURS)

        if existing:
            existing.response_data = serialized
            existing.expires_at = expires
        else:
            entry = TMDBCache(
                cache_key=cache_key,
                response_data=serialized,
                expires_at=expires
            )
            self.db.add(entry)
        self.db.commit()
```

### Step 2.5 — AuthService

**File:** `backend/app/services/auth_service.py`

Handles user registration, login, and password hashing. Works with the `SecurityUtils` in `core/security.py`.

```python
"""
AuthService: Handles user registration and authentication.
Passwords are hashed with bcrypt. JWTs are issued on successful login.
"""
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User
from app.core.security import create_access_token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, username: str, email: str, password: str) -> User:
        """Creates a new user. Raises ValueError if username/email already exists."""
        if self.db.query(User).filter(User.email == email).first():
            raise ValueError("Email already registered.")
        if self.db.query(User).filter(User.username == username).first():
            raise ValueError("Username already taken.")

        hashed = pwd_context.hash(password)
        user = User(username=username, email=email, hashed_password=hashed)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, email: str, password: str) -> str:
        """Validates credentials and returns a signed JWT. Raises ValueError on failure."""
        user = self.db.query(User).filter(User.email == email).first()
        if not user or not pwd_context.verify(password, user.hashed_password):
            raise ValueError("Invalid email or password.")
        return create_access_token(data={"sub": str(user.id)})
```

**`backend/app/core/security.py`:**
```python
"""JWT creation and validation utilities."""
from datetime import datetime, timedelta
from jose import JWTError, jwt
from app.core.config import settings

def create_access_token(data: dict) -> str:
    """Creates a signed JWT with an expiry."""
    expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {**data, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> dict:
    """Decodes a JWT. Raises JWTError if invalid or expired."""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
```

---

## Phase 3 — Backend Application Layer (FastAPI Routes)

The application layer wires services together and exposes HTTP endpoints. Each router file maps to one domain. No business logic lives here — that belongs in the service layer.

### Step 3.1 — App Entry Point

**File:** `backend/app/main.py`

```python
"""
FastAPI application entry point.
Registers all routers and configures CORS for the React frontend.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, mood, movies

app = FastAPI(title="Mood Movie Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(mood.router, prefix="/mood", tags=["Mood Analysis"])
app.include_router(movies.router, prefix="/movies", tags=["Movies"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

### Step 3.2 — Auth Routes

**File:** `backend/app/api/routes/auth.py`

```
POST /auth/register
  Body: { username, email, password }
  Response: { message: "User created" }

POST /auth/login
  Body: { email, password }
  Response: { access_token, token_type: "bearer" }
```

Both endpoints use the `AuthService`. Wrap calls in try/except and return proper HTTP error codes (400 for validation errors, 401 for bad credentials).

### Step 3.3 — Mood Analysis Route

**File:** `backend/app/api/routes/mood.py`

This is the core endpoint — the one called when the user clicks "Find my Vibe."

```
POST /mood/analyze
  Header: Authorization: Bearer <token>   (protected route)
  Body: { text: "I just finished an 8 hour exam..." }
  Response: {
    emotion: "stress",
    confidence: 0.87,
    emotion_scores: { stress: 0.87, fatigue: 0.62, ... },
    genre_tags: ["comedy", "animation", "family"],
    movies: [
      {
        tmdb_id: 12345,
        title: "Movie Name",
        year: "2022",
        overview: "...",
        poster_path: "https://image.tmdb.org/...",
        trailer_url: "https://www.youtube.com/embed/...",
        rating: 7.8
      },
      ...  (up to 15 movies)
    ]
  }
```

**Route implementation flow (exactly matching the Sequence Diagram from Assignment 3):**

1. Validate the JWT (dependency injector `get_current_user`).
2. Instantiate `HuggingFaceService` and call `classify_emotion(text)`.
3. Instantiate `DecompressionEngine` and call `map_to_tags(emotion_dict)`.
4. Instantiate `GraphService` and call `query_graph(tags)` → get list of TMDB IDs.
5. Instantiate `TMDBService` and for each TMDB ID call `get_trailer_url()`.
6. Also fetch movie metadata for each ID.
7. Build the `movies` response array (max 15 items).
8. Save the session to PostgreSQL `user_sessions` table.
9. Return the full response object.

Handle the HuggingFace timeout alternate flow: if `emotion_dict` comes back as `{neutral: 1.0}` from the fallback, include a `fallback: true` flag in the response so the frontend can show the "AI is taking a break" message from the SRS.

### Step 3.4 — Movies Routes

**File:** `backend/app/api/routes/movies.py`

```
GET /movies/trending          ← PUBLIC (no auth required — shown on dashboard before login)
  Response: list of movie objects

GET /movies/{movie_id}        ← PUBLIC
  Response: full movie detail including cast, synopsis, rating, trailer_url
  (Used by MovieDetailPage)

GET /movies/prefetch          ← PROTECTED (requires JWT)
  Query params: ?ids=123,456,789
  Response: list of movie objects for given IDs
  (Used by the frontend lazy-loading prefetch hook — only called during a mood session)
```

> **Router ordering note:** In FastAPI, `/movies/trending` must be registered **before** `/movies/{movie_id}` in the router, otherwise FastAPI will try to match the string `"trending"` as a `movie_id` integer and return a 422 error.

### Step 3.5 — Protected Route Dependency

**File:** `backend/app/core/dependencies.py`

```python
"""FastAPI dependency that validates JWT and returns the current user."""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from app.core.security import decode_access_token
from app.db.postgres import get_db
from app.models.user import User
from sqlalchemy.orm import Session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Validates JWT token and returns the User object. Raises 401 if invalid."""
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
```

---

## Phase 4 — Frontend Presentation Layer

Build the frontend in a logical order: layout shell → auth pages → dashboard → mood modal → mood player → movie detail.

### Step 4.1 — Global Setup

**Axios client with JWT interceptor** (`src/api/client.js`):
```javascript
// Automatically attaches the JWT from localStorage to every outgoing request.
import axios from "axios";

const client = axios.create({ baseURL: "http://localhost:8000" });

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default client;
```

**Auth Context** (`src/context/AuthContext.jsx`):
Global state for the logged-in user and token. Wraps the entire app. Provides `login()`, `logout()`, and `user` to all components via `useContext`.

**React Router setup** (`src/App.jsx`):
Define routes for `/`, `/login`, `/register`, `/movies/:id`. Use `PrivateRoute` wrapper to redirect unauthenticated users away from `/` and `/movies/:id`.

### Step 4.2 — Auth Pages

Build `LoginForm.jsx` and `RegisterForm.jsx`. These are straightforward controlled forms. On successful login, store the JWT in `localStorage` and redirect to the home dashboard. On error, display the error message from the API response inline.

### Step 4.3 — Main Dashboard (Letterboxd Style)

**`src/pages/Home.jsx`:**
- On mount, call `GET /movies/trending` and display results in a `MovieGrid`.
- Render the `Navbar` at the top with a "Mood Matcher" button.

**`src/components/dashboard/MovieGrid.jsx`:**
- Renders a responsive CSS grid of `MovieCard` components.
- Each card shows the movie poster, title, year, and TMDB rating.
- Clicking a card navigates to `/movies/:id`.

**`src/components/layout/Navbar.jsx`:**
- Shows the app name/logo on the left.
- Shows nav links (Home, My History) and the user's username + logout on the right.
- Contains the **"Mood Matcher"** button that opens `MoodInputModal`.

### Step 4.4 — Mood Input Modal

**`src/components/mood/MoodInputModal.jsx`:**

This is the overlay that appears when the user clicks "Mood Matcher." It sits on top of the dashboard — the dashboard content is still visible behind it.

UI Elements:
- A semi-transparent dark backdrop covering the full screen.
- A centered card with a `<textarea>` for the mood text input.
- A "Find my Vibe" submit button.
- A loading spinner/state that shows "Analyzing your mood..." while the API call is in progress.
- Error state that shows the fallback message if the API returns `fallback: true`.

On submit:
1. Set loading state to `true`.
2. Call `POST /mood/analyze` with the text.
3. On success, store the `movies` array in state and transition to `MoodPlayer`.
4. On failure, show an error message.

### Step 4.5 — Mood Player (The Core Feature)

**`src/components/mood/MoodPlayer.jsx`:**

This is the TikTok-style vertical swipeable trailer feed. It is the most technically complex frontend component.

**State:**
```javascript
const [trailers, setTrailers] = useState(movies);    // full array from API
const [currentIndex, setCurrentIndex] = useState(0);  // which trailer is playing
const [prefetchBuffer, setPrefetchBuffer] = useState([]); // pre-loaded next 3 URLs
```

**Layout:**
- A fixed overlay window (distinct from the full-screen dashboard).
- A single `<iframe>` showing the current trailer's YouTube embed URL with `autoplay=1&mute=1`.
- Scroll/swipe event listener on the container that advances `currentIndex`.
- An "X" close button in the corner to dismiss the player and return to the dashboard.
- A "Go to Movie Page" button that navigates to `/movies/:tmdb_id`.
- The detected emotion and a pill badge showing it (e.g. "😌 Feeling: Stress → Comedy picks").

**Lazy Loading & Prefetch (`src/hooks/useMoodPlayer.js`):**

This hook implements FR-04. It watches `currentIndex` and whenever it changes, it calls `GET /movies/prefetch` for the next 3 movie IDs that are not yet in the buffer.

```javascript
// useMoodPlayer.js — implements the 3-video prefetch buffer (FR-04)
useEffect(() => {
  const nextIds = trailers
    .slice(currentIndex + 1, currentIndex + 4)
    .map(m => m.tmdb_id);
  // Prefetch these IDs in the background — user never sees a loading screen
  prefetchMovies(nextIds).then(data => setPrefetchBuffer(data));
}, [currentIndex]);
```

**Scroll snapping:** Use CSS `scroll-snap-type: y mandatory` on the container and `scroll-snap-align: start` on each slide for the native snap-to-trailer behavior.

**End of feed:** When `currentIndex >= trailers.length - 2`, trigger a new `GET /movies/prefetch` call with fresh IDs and append to the `trailers` array. Show "Loading more..." while this happens.

### Step 4.6 — Movie Detail Page

**`src/pages/MovieDetail.jsx`:**

When the user clicks "Go to Movie Page" from the Mood Player, they land here.

UI elements:
- Full-width backdrop image from TMDB.
- Movie poster, title, tagline, and release year.
- TMDB rating displayed as stars or a score badge.
- Synopsis paragraph.
- Cast grid (`CastGrid.jsx`): show up to 10 cast members with their profile photos and character names.
- An embedded YouTube trailer iframe (the same embed URL from the mood feed).
- A "Back to Dashboard" button.

Data: call `GET /movies/{movie_id}` on mount.

---

## Phase 5 — Integration & End-to-End Wiring

At this point all individual pieces exist. This phase is about connecting them and verifying the full flow works.

### Step 5.1 — Verify the Complete Happy Path

Walk through this exact flow manually:

1. Start the backend: `uvicorn app.main:app --reload`
2. Start the frontend: `npm run dev`
3. Register a new user account.
4. Log in. Verify the JWT is stored and the dashboard loads with trending movies.
5. Click "Mood Matcher." Type "I just finished a grinding 8 hour exam and my brain is fried."
6. Click "Find my Vibe."
7. Verify the API call goes out to `/mood/analyze`.
8. Verify the backend: calls HuggingFace → gets emotion dict → calls DecompressionEngine → calls GraphService → calls TMDBService → returns movie list.
9. Verify the Mood Player opens and auto-plays the first trailer.
10. Scroll/swipe to the next trailer. Verify it plays immediately without a loading screen.
11. Click "Go to Movie Page." Verify the detail page loads with full cast and synopsis.
12. Click "Back to Dashboard." Verify the dashboard is still intact.

### Step 5.2 — Verify the Alternate Flows

- **HuggingFace timeout:** Temporarily set timeout to 0 seconds in the service. Verify the fallback emotion is returned and the frontend shows the "AI is taking a break" message.
- **End of feed:** Scroll through all 15 initial trailers. Verify the "Loading more..." animation appears and new trailers are fetched and appended.
- **Unauthenticated access:** Try accessing `/movies/trending` without a token in Postman. Verify 401 is returned.
- **Invalid mood text:** Submit an empty string. Verify the frontend shows a validation error and does not call the API.

### Step 5.3 — CORS & Environment Check

- Confirm the React dev server (`localhost:5173`) is in the FastAPI CORS `allow_origins` list.
- Confirm all `.env` values are loaded correctly using `print(settings.TMDB_API_KEY)` in a test script.
- Confirm Neo4j is seeded with enough movies that graph queries return results for all emotion tags.

---

## Phase 6 — Testing

Testing is 0% of the final grade label but 100% of what makes the live demo not crash. Write tests for every service and every route.

### Step 6.1 — Backend Unit Tests

Use `pytest`. Create test files in `backend/tests/`.

**`test_decompression.py`:** Test every emotion branch in `DecompressionEngine.map_to_tags()`. Test the fallback. Verify stress → comedy tags.

**`test_huggingface.py`:** Mock the transformer pipeline (do not load the real model in unit tests — it is too slow). Test that `classify_emotion` returns a dict. Test that timeout returns the fallback.

**`test_auth.py`:** Test `register()` creates a user. Test duplicate email/username raises `ValueError`. Test `login()` returns a token. Test wrong password raises `ValueError`.

**`test_tmdb.py`:** Mock `requests.get` using `unittest.mock.patch`. Test `fetch_movies` returns a list. Test cache hit returns cached data without calling the network. Test `get_trailer_url` extracts the correct YouTube key.

**`test_graph.py`:** Use a mock Neo4j session. Test that `query_graph` runs the correct Cypher and returns TMDB IDs.

Run all tests:
```bash
cd backend
pytest tests/ -v
```

### Step 6.2 — Backend Integration Tests (API-level)

Use FastAPI's `TestClient` to test the full HTTP stack.

```python
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200

def test_register_and_login():
    r = client.post("/auth/register", json={"username": "test", "email": "t@t.com", "password": "pass"})
    assert r.status_code == 200
    r = client.post("/auth/login", json={"email": "t@t.com", "password": "pass"})
    assert "access_token" in r.json()

def test_analyze_requires_auth():
    r = client.post("/mood/analyze", json={"text": "I feel great"})
    assert r.status_code == 401

def test_analyze_full_flow():
    # login first, then call analyze with token
    ...
```

### Step 6.3 — Frontend Manual Test Checklist

Go through each item before the demo:

- [ ] Register form shows errors on invalid input (empty fields, mismatched passwords).
- [ ] Login form shows error on wrong credentials.
- [ ] Dashboard loads and shows trending movie posters.
- [ ] "Mood Matcher" button opens the input modal.
- [ ] Submitting empty text in the modal shows a validation error.
- [ ] Submitting valid text shows the loading spinner then transitions to the Mood Player.
- [ ] Mood Player auto-plays the first trailer.
- [ ] Scrolling down snaps to the next trailer.
- [ ] The 3-video prefetch means there is no loading screen between trailers.
- [ ] "Go to Movie Page" navigates to the detail page with correct movie info.
- [ ] Cast grid shows profile photos.
- [ ] "Back to Dashboard" works and preserves dashboard state.
- [ ] App is responsive on mobile screen size (375px width).
- [ ] App works in Chrome, Firefox, and Safari.

---

## Phase 7 — Code Quality & Documentation Pass

This phase is specifically for the 15% Code Quality grade criterion.

### Step 7.1 — Docstrings and Comments

Every file, class, and function must have a docstring explaining:
- What it does (one line).
- What its inputs and outputs are.
- Any important design decisions or SRS references (e.g. `# Implements FR-02: Decompression Logic`).

### Step 7.2 — Code Review Checklist

Go through every file and verify:

- [ ] No hardcoded API keys or secrets — everything comes from `settings`/`.env`.
- [ ] No duplicate logic — if two functions do the same thing, extract it.
- [ ] All exceptions are caught and handled with meaningful error messages.
- [ ] All Pydantic schemas have proper type annotations.
- [ ] All React components are functional (no class components).
- [ ] React components do not contain API call logic — that lives in hooks or context.
- [ ] Consistent naming: `snake_case` for Python, `camelCase` for JavaScript.
- [ ] Remove all `print()` debug statements from production code paths (use `logging` module instead).

### Step 7.3 — README.md

Write a clear `README.md` at the project root. Include:

1. **Project description** (one paragraph, what it does and why).
2. **Architecture overview** (reference the layered architecture from Assignment 3).
3. **Prerequisites** (Python 3.11+, Node 18+, PostgreSQL, Neo4j).
4. **Setup instructions** — step by step, from cloning the repo to having a working local instance.
5. **Environment variables** — link to `.env.example` and explain each variable.
6. **Running the project** — exact commands to start backend and frontend.
7. **Running the tests** — exact command.
8. **Team members and roll numbers.**

### Step 7.4 — User Manual (Optional but Recommended)

Write `USER_MANUAL.md` with screenshots. Walk through:
1. Creating an account.
2. Using the Mood Matcher feature.
3. Navigating the Mood Player.
4. Viewing a Movie Detail page.

---

## Phase 8 — Final Demo Preparation

### Step 8.1 — Demo Script

Write out the exact demo flow you will perform live, in order, so neither team member has to improvise:

1. Open the app in the browser. Show the Letterboxd-style dashboard.
2. Click "Mood Matcher." Explain the concept (30 seconds max).
3. Type "I just finished a grinding 8 hour exam and my brain is fried." Submit.
4. Show the emotion result badge ("Detected: Stress → Comedy picks").
5. Show the first trailer auto-playing.
6. Scroll through 3–4 trailers. Mention the prefetch buffer — "notice no loading screen."
7. Click "Go to Movie Page" on one you like. Walk through the detail page.
8. Click "Back to Dashboard." Show the traditional browsing experience.
9. Be ready to explain the architecture diagram from Assignment 3 if asked.

### Step 8.2 — Prepare for Viva Questions

Both team members must be able to answer all of these:

- Why did you choose FastAPI over Django/Flask?
- How does the HuggingFace emotion classifier work?
- Explain the Decompression Engine with an example.
- Why did you use Neo4j instead of just using the TMDB API directly?
- How does the 3-video prefetch buffer work and why is it important?
- What is the difference between the PostgreSQL and Neo4j data stores?
- How does JWT authentication work in your system?
- What happens if the HuggingFace API times out?
- How does the layered architecture enforce separation of concerns?
- Where is the TMDB API response cached and why?

### Step 8.3 — Final Source Code Packaging

- Push all code to GitHub. Make a final commit: `"Final submission - code freeze"`.
- Confirm the `.env.example` is committed but `.env` is in `.gitignore`.
- Confirm `requirements.txt` is up to date: `pip freeze > requirements.txt`.
- Confirm `README.md` has complete setup instructions that a fresh machine can follow.

---

## Implementation Order Summary

Follow this exact sequence to avoid dependency blockages:

| Order | Task | Who |
|-------|------|-----|
| 1 | Phase 0: Repo, env, folder structure, install dependencies | Both |
| 2 | Phase 1.1: PostgreSQL ORM models + Alembic migrations | Abdullah |
| 3 | Phase 1.2–1.3: Neo4j schema + seeding script | Hamza |
| 4 | Phase 1.4: DB connection modules | Abdullah |
| 5 | Phase 2.1: HuggingFaceService | Hamza |
| 6 | Phase 2.2: DecompressionEngine | Abdullah |
| 7 | Phase 2.3: GraphService | Hamza |
| 8 | Phase 2.4: TMDBService | Abdullah |
| 9 | Phase 2.5: AuthService + security.py | Hamza |
| 10 | Phase 3.1–3.2: FastAPI app entry + auth routes | Hamza |
| 11 | Phase 3.3: `/mood/analyze` route (the big one) | Both |
| 12 | Phase 3.4: `/movies` routes | Abdullah |
| 13 | Phase 4.1–4.2: Axios client + Auth pages | Hamza |
| 14 | Phase 4.3: Main dashboard | Abdullah |
| 15 | Phase 4.4: Mood Input Modal | Hamza |
| 16 | Phase 4.5: Mood Player + useMoodPlayer hook | Both |
| 17 | Phase 4.6: Movie Detail Page | Abdullah |
| 18 | Phase 5: Full integration + alternate flow testing | Both |
| 19 | Phase 6: Unit + integration tests | Both |
| 20 | Phase 7: Code quality, comments, README | Both |
| 21 | Phase 8: Demo prep, viva prep, final push | Both |

---

## Key Technical Decisions to Remember

These decisions came from the SRS and Assignment 3 and must be preserved in the code exactly:

- **HuggingFace model:** `j-hartmann/emotion-english-distilroberta-base` (already validated in the notebook).
- **Emotion timeout fallback:** 3 seconds. Returns `{neutral: 1.0}`. Frontend shows "AI is taking a break" message.
- **Trailer buffer size:** Always maintain 3 pre-fetched trailers ahead of the current one (FR-04).
- **Max movies per mood session:** 15 (FR-03).
- **TMDB cache TTL:** 6 hours in PostgreSQL.
- **JWT expiry:** 24 hours (1440 minutes).
- **Mood Player is a modal overlay:** It does NOT replace the dashboard — the dashboard is still behind it.
- **Stress/fatigue decompression:** These map to comedy/lighthearted content, NOT to more stressful content (FR-02).

---

*End of Plan — Total Phases: 8 | Total Steps: 45+*  
*This plan covers 100% of the SRS Must-Have and Should-Have requirements.*