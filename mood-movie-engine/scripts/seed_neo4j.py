"""
Neo4j Graph Database Seeding Script (Extended)
===============================================
Safe to re-run at any time — uses MERGE so existing nodes/edges are
never duplicated. Only new movies/actors/directors are added.

Usage:
    cd mood-movie-engine/backend
    python ../../scripts/seed_neo4j.py

What it does:
  1. Fetches popular movies from TMDB /discover/movie for each target genre.
  2. Also seeds TMDB top-rated and now-playing lists for broader coverage.
  3. Fetches cast+crew credits for each movie.
  4. Creates Movie, Genre, Actor, Director nodes using MERGE (idempotent).
  5. Creates BELONGS_TO, FEATURES, DIRECTED_BY relationships.

Target: ~1,000+ movies across all emotion-mapped genres.
Runtime: ~10-20 minutes (respects TMDB rate limit of 40 req/10s).
"""
import sys
import time
import os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import requests
from neo4j import GraphDatabase

# ── Load .env (same approach as check_neo4j.py) ─────────────────────────────
env_path = Path(__file__).parent.parent / "backend" / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())

# ── Configuration ────────────────────────────────────────────────────────────
TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "")
TMDB_BASE = "https://api.themoviedb.org/3"

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "")

# Target genres — covers all emotion→tag mappings in DecompressionEngine
TARGET_GENRES = {
    35:    "Comedy",
    12:    "Adventure",
    28:    "Action",
    53:    "Thriller",
    9648:  "Mystery",
    18:    "Drama",
    16:    "Animation",
    10751: "Family",
    10749: "Romance",
    27:    "Horror",
    80:    "Crime",
    878:   "Science Fiction",
    99:    "Documentary",
    10402: "Music",
    36:    "History",
}

PAGES_PER_GENRE = 8   # 8 pages × 20 = 160 movies per genre → ~2,000+ total

# Extra TMDB list endpoints to broaden coverage beyond genre discover
EXTRA_LISTS = [
    "/movie/top_rated",
    "/movie/popular",
    "/movie/now_playing",
]
EXTRA_LIST_PAGES = 10  # 10 pages × 20 = 200 extra movies per list

# ── Helpers ──────────────────────────────────────────────────────────────────

def tmdb_get(endpoint: str, params: dict) -> dict:
    """Makes a TMDB API request with rate-limit awareness."""
    params["api_key"] = TMDB_API_KEY
    try:
        r = requests.get(f"{TMDB_BASE}{endpoint}", params=params, timeout=5)
        if r.status_code == 429:
            print("  [Rate limit] Sleeping 10 seconds...")
            time.sleep(10)
            return tmdb_get(endpoint, params)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"  [Error] {endpoint}: {e}")
        return {}


def fetch_movies_for_genre(genre_id: int, pages: int = PAGES_PER_GENRE) -> list[dict]:
    """Fetches movies for a genre across multiple pages."""
    movies = []
    for page in range(1, pages + 1):
        data = tmdb_get("/discover/movie", {
            "with_genres": genre_id,
            "sort_by":     "popularity.desc",
            "page":        page,
            "language":    "en-US",
        })
        results = data.get("results", [])
        if not results:
            break
        movies.extend(results)
        time.sleep(0.25)
    return movies


def fetch_movies_from_list(endpoint: str, pages: int = EXTRA_LIST_PAGES) -> list[dict]:
    """Fetches movies from a TMDB list endpoint (top_rated, popular, now_playing)."""
    movies = []
    for page in range(1, pages + 1):
        data = tmdb_get(endpoint, {"page": page, "language": "en-US"})
        results = data.get("results", [])
        if not results:
            break
        movies.extend(results)
        time.sleep(0.25)
    return movies


def fetch_credits(movie_id: int) -> dict:
    """Fetches cast and crew for a movie."""
    data = tmdb_get(f"/movie/{movie_id}/credits", {})
    time.sleep(0.25)
    return data


# ── Cypher Merge Statements ──────────────────────────────────────────────────

MERGE_MOVIE = """
MERGE (m:Movie {tmdb_id: $tmdb_id})
SET m.title = $title,
    m.year = $year,
    m.overview = $overview,
    m.poster_path = $poster_path,
    m.rating = $rating
"""

MERGE_GENRE = """
MERGE (g:Genre {name: $name})
SET g.tmdb_id = $tmdb_id
"""

MERGE_MOVIE_GENRE = """
MATCH (m:Movie {tmdb_id: $movie_id})
MATCH (g:Genre {name: $genre_name})
MERGE (m)-[:BELONGS_TO]->(g)
"""

# NOTE: Actor and Director use person_id (not tmdb_id) to match neo4j_driver.py
MERGE_ACTOR = """
MERGE (a:Actor {person_id: $person_id})
SET a.name = $name
"""

MERGE_MOVIE_ACTOR = """
MATCH (m:Movie {tmdb_id: $movie_id})
MATCH (a:Actor {person_id: $person_id})
MERGE (m)-[:FEATURES]->(a)
"""

MERGE_DIRECTOR = """
MERGE (d:Director {person_id: $person_id})
SET d.name = $name
"""

MERGE_MOVIE_DIRECTOR = """
MATCH (m:Movie {tmdb_id: $movie_id})
MATCH (d:Director {person_id: $person_id})
MERGE (m)-[:DIRECTED_BY]->(d)
"""

CREATE_CONSTRAINTS = [
    "CREATE CONSTRAINT movie_tmdb_id    IF NOT EXISTS FOR (m:Movie)    REQUIRE m.tmdb_id    IS UNIQUE",
    "CREATE CONSTRAINT genre_name       IF NOT EXISTS FOR (g:Genre)    REQUIRE g.name       IS UNIQUE",
    "CREATE CONSTRAINT actor_person_id  IF NOT EXISTS FOR (a:Actor)    REQUIRE a.person_id  IS UNIQUE",
    "CREATE CONSTRAINT dir_person_id    IF NOT EXISTS FOR (d:Director) REQUIRE d.person_id  IS UNIQUE",
]


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Mood Movie Engine — Neo4j Seeding Script")
    print("=" * 60)

    # Connect to Neo4j
    print(f"\n[1/4] Connecting to Neo4j at {NEO4J_URI}...")
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        driver.verify_connectivity()
        print("  [OK] Connected successfully.")
    except Exception as e:
        print(f"  [FAIL] Connection failed: {e}")
        print("  Make sure the moodmovie Neo4j instance is RUNNING in Neo4j Desktop.")
        sys.exit(1)

    # Create uniqueness constraints
    print("\n[2/4] Creating uniqueness constraints...")
    with driver.session() as session:
        for constraint in CREATE_CONSTRAINTS:
            try:
                session.run(constraint)
                print(f"  [OK] {constraint[:60]}...")
            except Exception as e:
                print(f"  [--] Constraint may already exist.")

    def seed_movies(session, movies: list[dict], genre_name: str | None = None):
        """Seeds a list of raw TMDB movie dicts into Neo4j. Returns count of newly processed."""
        newly_processed = 0
        for movie in movies:
            movie_id = movie.get("id")
            if not movie_id:
                continue

            release = movie.get("release_date", "")
            year = int(release[:4]) if release and len(release) >= 4 else 0

            # Upsert Movie node
            session.run(
                MERGE_MOVIE,
                tmdb_id=movie_id,
                title=movie.get("title", ""),
                year=year,
                overview=movie.get("overview", "")[:500],
                poster_path=movie.get("poster_path", ""),
                rating=round(movie.get("vote_average", 0.0), 1),
            )

            # Link Movie → Genre (only when we know the genre)
            if genre_name:
                session.run(MERGE_MOVIE_GENRE, movie_id=movie_id, genre_name=genre_name)

                # Also link movie's genre_ids list so cross-genre edges are created
                for gid in movie.get("genre_ids", []):
                    gname = TARGET_GENRES.get(gid)
                    if gname and gname != genre_name:
                        session.run(MERGE_GENRE, name=gname, tmdb_id=gid)
                        session.run(MERGE_MOVIE_GENRE, movie_id=movie_id, genre_name=gname)

            # Credits — skip if already processed
            if movie_id not in processed_ids:
                processed_ids.add(movie_id)
                credits = fetch_credits(movie_id)

                # Top 8 cast members
                for actor in credits.get("cast", [])[:8]:
                    pid = actor.get("id")
                    if pid:
                        session.run(MERGE_ACTOR, person_id=pid, name=actor.get("name", ""))
                        session.run(MERGE_MOVIE_ACTOR, movie_id=movie_id, person_id=pid)

                # Director(s)
                for crew_member in credits.get("crew", []):
                    if crew_member.get("job") == "Director":
                        pid = crew_member.get("id")
                        if pid:
                            session.run(MERGE_DIRECTOR, person_id=pid, name=crew_member.get("name", ""))
                            session.run(MERGE_MOVIE_DIRECTOR, movie_id=movie_id, person_id=pid)
                        break

                newly_processed += 1

        return newly_processed

    # ── Seed by genre ─────────────────────────────────────────────────────────
    print(f"\n[3/5] Seeding {len(TARGET_GENRES)} genres × {PAGES_PER_GENRE} pages each...")
    total_new = 0
    processed_ids: set[int] = set()

    for genre_id, genre_name in TARGET_GENRES.items():
        print(f"\n  ▶ Genre: {genre_name}")
        movies = fetch_movies_for_genre(genre_id)
        print(f"    Fetched {len(movies)} movies from TMDB.")

        with driver.session() as session:
            session.run(MERGE_GENRE, name=genre_name, tmdb_id=genre_id)
            n = seed_movies(session, movies, genre_name)
            total_new += n
            print(f"    Seeded {n} new movies (total unique so far: {len(processed_ids)}).")

    # ── Seed extra lists (top-rated, popular, now-playing) ────────────────────
    print(f"\n[4/5] Seeding extra TMDB lists ({EXTRA_LIST_PAGES} pages each)...")
    for endpoint in EXTRA_LISTS:
        print(f"\n  ▶ List: {endpoint}")
        movies = fetch_movies_from_list(endpoint)
        print(f"    Fetched {len(movies)} movies.")
        with driver.session() as session:
            # Link to genres via genre_ids field on each movie
            for gid, gname in TARGET_GENRES.items():
                session.run(MERGE_GENRE, name=gname, tmdb_id=gid)
            n = seed_movies(session, movies, genre_name=None)
            # Attach genre edges via genre_ids for extra-list movies
            for movie in movies:
                mid = movie.get("id")
                if mid:
                    for gid in movie.get("genre_ids", []):
                        gname = TARGET_GENRES.get(gid)
                        if gname:
                            try:
                                session.run(MERGE_MOVIE_GENRE, movie_id=mid, genre_name=gname)
                            except Exception:
                                pass
            total_new += n
            print(f"    Seeded {n} new movies (total unique so far: {len(processed_ids)}).")

    print(f"\n[5/5] Seeding complete!")
    print(f"  Unique movies newly processed (credits fetched): {len(processed_ids)}")
    print(f"  Run in Neo4j Browser to verify:")
    print(f"    MATCH (n) RETURN labels(n)[0] AS label, count(n) AS total ORDER BY total DESC")

    driver.close()


if __name__ == "__main__":
    main()
