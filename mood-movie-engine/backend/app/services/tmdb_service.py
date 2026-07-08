"""
TMDBService: Comprehensive wrapper for The Movie Database (TMDB) API.
Implements FR-03: TMDB Integration with PostgreSQL caching.

Key design decisions:
  - Single enriched API call per movie:
    GET /movie/{id}?append_to_response=credits,videos,images
    This returns details + cast/crew + trailer videos + poster/backdrop images
    all in one HTTP request — no separate calls needed.

  - Video priority: Clip → Trailer → Teaser → Featurette → any YouTube video
    If nothing found on TMDB, falls back to a YouTube search URL.

  - Image URLs are built from TMDB's CDN at https://image.tmdb.org/t/p/
    Poster:   w500  (card thumbnails)
    Backdrop: w1280 (hero/detail page full-width)
    Profile:  w185  (cast headshots)

  - Cache TTL: 6 hours in PostgreSQL tmdb_cache table.
"""
import json
import logging
import urllib.parse
from datetime import datetime, timedelta, timezone
from typing import Optional

import requests
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.cache import TMDBCache

logger = logging.getLogger(__name__)

TMDB_BASE_URL   = "https://api.themoviedb.org/3"
IMG_W500        = "https://image.tmdb.org/t/p/w500"
IMG_W780        = "https://image.tmdb.org/t/p/w780"
IMG_W1280       = "https://image.tmdb.org/t/p/w1280"
IMG_ORIGINAL    = "https://image.tmdb.org/t/p/original"
IMG_W185        = "https://image.tmdb.org/t/p/w185"     # cast headshots
CACHE_TTL_HOURS = 6

# Video type priority — highest first
VIDEO_PRIORITY = ["Clip", "Trailer", "Teaser", "Featurette", "Behind the Scenes"]


class TMDBService:
    """
    Handles all TMDB API communication with PostgreSQL-backed caching.
    Each instance is tied to a SQLAlchemy session injected by FastAPI.
    """

    def __init__(self, db: Session):
        self.db = db
        self.api_key = settings.TMDB_API_KEY

    # ─── Core: Enriched Single-Call Movie Fetch ──────────────────────────────

    def get_movie_detail(self, movie_id: int) -> Optional[dict]:
        """
        Fetches EVERYTHING about a movie in one API call using append_to_response.
        Response contains: details + credits (cast/crew) + videos + images.

        Endpoints used (all merged into one TMDB request):
          GET /movie/{id}
          GET /movie/{id}/credits      (append_to_response=credits)
          GET /movie/{id}/videos       (append_to_response=videos)
          GET /movie/{id}/images       (append_to_response=images)

        Args:
            movie_id: TMDB integer movie ID.

        Returns:
            Full enriched raw dict from TMDB, or None on failure.
        """
        cache_key = f"detail_v2_{movie_id}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            logger.info(f"[TMDBService] Cache HIT: {cache_key}")
            return cached

        data = self._get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            {
                "api_key": self.api_key,
                "append_to_response": "credits,videos,images",
                "include_image_language": "en,null",  # Prefer English images
            }
        )
        if data:
            self._save_to_cache(cache_key, data)
        return data

    def search_movie_by_title(self, title: str) -> Optional[dict]:
        """
        Searches TMDB by movie title and returns full enriched detail for the top result.
        Used by the Gemini pipeline to resolve Gemini-suggested titles into movie objects.

        Args:
            title: Movie title string from Gemini suggestion.

        Returns:
            Enriched movie dict (same as get_movie_detail) or None if not found.
        """
        search_cache_key = f"search_{title.lower().strip()[:60]}"
        cached_id = self._get_from_cache(search_cache_key)
        if cached_id is not None:
            return self.get_movie_detail(cached_id.get("id")) if cached_id else None

        data = self._get(f"{TMDB_BASE_URL}/search/movie", {
            "api_key": self.api_key,
            "query": title,
            "page": 1,
            "language": "en-US",
        })
        results = data.get("results", []) if data else []
        if not results:
            logger.warning(f"[TMDBService] No TMDB result for title: '{title}'")
            self._save_to_cache(search_cache_key, None)
            return None

        movie_id = results[0]["id"]
        self._save_to_cache(search_cache_key, {"id": movie_id})
        return self.get_movie_detail(movie_id)

    # ─── Discover & Trending ─────────────────────────────────────────────────

    def fetch_movies_by_genres(self, genre_ids: list[int], page: int = 1) -> list[dict]:
        """
        Fetches movies filtered by TMDB genre IDs via /discover/movie.
        Returns raw TMDB movie stubs — use build_movie_item() to format them.

        Args:
            genre_ids: List of TMDB genre ID integers.
            page: Page number (1-based).

        Returns:
            List of raw movie stub dicts from TMDB /discover/movie.
        """
        cache_key = f"genres_{'_'.join(map(str, sorted(genre_ids)))}_p{page}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached

        genre_str = ",".join(map(str, genre_ids))
        data = self._get(f"{TMDB_BASE_URL}/discover/movie", {
            "api_key": self.api_key,
            "with_genres": genre_str,
            "sort_by": "popularity.desc",
            "page": page,
            "language": "en-US",
            "vote_count.gte": 50,       # Filter out obscure films with no ratings
        })
        movies = data.get("results", []) if data else []
        self._save_to_cache(cache_key, movies)
        return movies

    def get_trending(self) -> list[dict]:
        """
        Fetches the week's trending movies via GET /trending/movie/week.

        Returns:
            List of raw trending movie stub dicts.
        """
        cache_key = "trending_week_v2"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached

        data = self._get(f"{TMDB_BASE_URL}/trending/movie/week", {"api_key": self.api_key})
        movies = data.get("results", []) if data else []
        self._save_to_cache(cache_key, movies)
        return movies

    def get_movie_recommendations(self, movie_id: int) -> list[dict]:
        """
        Fetches TMDB's own recommendation list for a movie.
        Used on the MovieDetailPage as "More Like This" section.

        Returns:
            List of raw movie stub dicts.
        """
        cache_key = f"recs_{movie_id}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached

        data = self._get(f"{TMDB_BASE_URL}/movie/{movie_id}/recommendations", {
            "api_key": self.api_key,
            "page": 1,
        })
        movies = data.get("results", []) if data else []
        self._save_to_cache(cache_key, movies)
        return movies

    # ─── Video / Trailer Extraction ──────────────────────────────────────────

    def extract_video_url(self, raw: dict, trailer_only: bool = False) -> Optional[str]:
        """
        Extracts the best available video embed URL from an enriched movie dict.

        Args:
            raw:          Full enriched movie dict from get_movie_detail().
            trailer_only: If True, skip Clip type entirely — used for detail page.
                          If False (default, reels), Clip is first priority.

        Returns:
            YouTube embed URL or YouTube search URL fallback.
        """
        videos_data = raw.get("videos", {})
        results = videos_data.get("results", [])
        youtube_videos = [v for v in results if v.get("site") == "YouTube" and v.get("key")]

        if not youtube_videos:
            title = raw.get("title", "")
            year = (raw.get("release_date", "") or "")[:4]
            query = urllib.parse.quote_plus(f"{title} {year} official trailer")
            logger.info(f"[TMDBService] No TMDB video for '{title}' — using YouTube search fallback.")
            return f"https://www.youtube.com/results?search_query={query}"

        by_type: dict[str, list[dict]] = {}
        for v in youtube_videos:
            t = v.get("type", "Other")
            by_type.setdefault(t, []).append(v)

        # For detail page: Trailer first, never return a Clip
        # For reels:       Clip first (short content), then Trailer
        priority = ["Trailer", "Teaser", "Featurette", "Behind the Scenes"] if trailer_only \
                   else VIDEO_PRIORITY

        for video_type in priority:
            videos_of_type = by_type.get(video_type, [])
            official = [v for v in videos_of_type if v.get("official")]
            chosen = (official or videos_of_type)
            if chosen:
                key = chosen[0]["key"]
                logger.info(f"[TMDBService] Using {video_type} video: {key}")
                return f"https://www.youtube.com/embed/{key}?autoplay=1&mute=1&rel=0&modestbranding=1"

        # Last resort: any video
        key = youtube_videos[0]["key"]
        return f"https://www.youtube.com/embed/{key}?autoplay=1&mute=1&rel=0&modestbranding=1"

    def get_video_url_for_id(self, movie_id: int, title: str = "") -> Optional[str]:
        """
        Gets a SHORT CLIP URL for a movie — used by MoodPlayer/Reels feed.
        Tries KinoCheck (Clip category only) first, then falls back to TMDB.
        Results cached for 6 hours.
        """
        cache_key = f"clip_kc_{movie_id}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached.get("url")

        # ── 1. KinoCheck — Clips only (short, engaging content for reels) ──
        try:
            from app.services.kinocheck_service import KinocheckService
            kc = KinocheckService()
            url = kc.get_video_for_tmdb_id(movie_id, title=title, clip_only=True)
            if url:
                self._save_to_cache(cache_key, {"url": url})
                return url
        except Exception as e:
            logger.warning(f"[TMDBService] KinoCheck clip lookup failed for {movie_id}: {e}")

        # ── 2. TMDB /videos fallback (Clip type preferred in extract_video_url) ──
        data = self._get(f"{TMDB_BASE_URL}/movie/{movie_id}/videos", {"api_key": self.api_key})
        if data:
            fake_raw = {"videos": data, "title": title, "release_date": ""}
            url = self.extract_video_url(fake_raw)
            if url:
                self._save_to_cache(cache_key, {"url": url})
                return url

        return None

    def get_trailer_url_for_id(self, movie_id: int, title: str = "") -> Optional[str]:
        """
        Gets a FULL TRAILER URL for a movie — used by the Movie Detail page.
        Tries KinoCheck (Trailer/Teaser) first, then falls back to TMDB videos.
        Results cached separately from clip cache.
        """
        cache_key = f"trailer_v2_{movie_id}"   # v2 = trailer-only, busts old clip cache
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached.get("url")

        # ── 1. KinoCheck — Trailers (not clips) ─────────────────────────────
        try:
            from app.services.kinocheck_service import KinocheckService
            kc = KinocheckService()
            url = kc.get_video_for_tmdb_id(movie_id, title=title, clip_only=False)
            if url:
                self._save_to_cache(cache_key, {"url": url})
                return url
        except Exception as e:
            logger.warning(f"[TMDBService] KinoCheck trailer lookup failed for {movie_id}: {e}")

        # ── 2. TMDB /videos fallback (Trailer priority, never Clip) ──────────
        data = self._get(f"{TMDB_BASE_URL}/movie/{movie_id}/videos", {"api_key": self.api_key})
        if data:
            fake_raw = {"videos": data, "title": title, "release_date": ""}
            url = self.extract_video_url(fake_raw, trailer_only=True)  # ← must not return Clips
            if url:
                self._save_to_cache(cache_key, {"url": url})
                return url

        return None

    # ─── Image URL Builders ───────────────────────────────────────────────────

    def _poster_url(self, path: Optional[str], size: str = IMG_W500) -> Optional[str]:
        """Builds a full TMDB CDN poster URL from a relative path."""
        return f"{size}{path}" if path else None

    def _backdrop_url(self, path: Optional[str]) -> Optional[str]:
        """Builds a full TMDB CDN backdrop URL (w1280) from a relative path."""
        return f"{IMG_W1280}{path}" if path else None

    def _profile_url(self, path: Optional[str]) -> Optional[str]:
        """Builds a full TMDB CDN profile image URL (w185) for cast headshots."""
        return f"{IMG_W185}{path}" if path else None

    def _best_poster(self, raw: dict) -> Optional[str]:
        """
        Picks the best poster image URL.
        Tries the /images endpoint first (highest voted English poster),
        falls back to the main poster_path field.
        """
        images = raw.get("images", {})
        posters = images.get("posters", [])

        # Filter for English posters with actual ratings, sort by vote_average desc
        eng_posters = [p for p in posters if p.get("iso_639_1") in ("en", None)]
        if eng_posters:
            best = max(eng_posters, key=lambda p: p.get("vote_average", 0))
            return self._poster_url(best.get("file_path"))

        # Fallback to main poster_path
        return self._poster_url(raw.get("poster_path"))

    def _best_backdrop(self, raw: dict) -> Optional[str]:
        """
        Picks the best backdrop image URL from /images data.
        Falls back to the main backdrop_path field.
        """
        images = raw.get("images", {})
        backdrops = images.get("backdrops", [])

        if backdrops:
            best = max(backdrops, key=lambda b: b.get("vote_average", 0))
            return self._backdrop_url(best.get("file_path"))

        return self._backdrop_url(raw.get("backdrop_path"))

    # ─── Response Builders ────────────────────────────────────────────────────

    def build_movie_item(self, raw: dict, video_url: Optional[str] = None) -> dict:
        """
        Transforms a raw TMDB movie dict into a clean MovieItem-compatible dict.

        Handles two cases:
          - Enriched dict (from get_movie_detail, has 'images' key):
              Uses _best_poster() / _best_backdrop() for highest-rated CDN images.
          - Stub dict (from /discover or /trending, no 'images' key):
              Falls back to _poster_url(raw['poster_path']) — basic CDN URL.

        Args:
            raw: Raw TMDB movie dict (stub or enriched).
            video_url: Pre-fetched video URL (optional).

        Returns:
            Dict matching the MovieItem Pydantic schema.
        """
        release = raw.get("release_date", "") or ""

        # Use best-rated images when enriched data is available
        if "images" in raw:
            poster   = self._best_poster(raw)
            backdrop = self._best_backdrop(raw)
        else:
            poster   = self._poster_url(raw.get("poster_path"))
            backdrop = self._backdrop_url(raw.get("backdrop_path"))

        # Genre names: enriched responses have [{id, name}], stubs only have genre_ids
        genres = [g["name"] for g in raw.get("genres", []) if isinstance(g, dict) and "name" in g]

        return {
            "tmdb_id":       raw.get("id", 0),
            "title":         raw.get("title", "Unknown"),
            "year":          release[:4] if release else "N/A",
            "overview":      (raw.get("overview", "") or "")[:300],
            "poster_path":   poster,
            "backdrop_path": backdrop,
            "trailer_url":   video_url,
            "rating":        round(raw.get("vote_average", 0.0), 1),
            "genres":        genres,
        }

    def build_detail_response(self, raw: dict) -> dict:
        """
        Transforms a full enriched TMDB detail dict (from get_movie_detail())
        into a MovieDetailResponse-compatible dict.

        Extracts from the single enriched API response:
          - Details: title, year, overview, tagline, runtime, rating, vote_count
          - Images:  best poster (from /images data), best backdrop
          - Videos:  best clip/trailer/teaser embed URL
          - Credits: director (from crew), top 10 cast with headshots
          - Genres:  genre name strings

        Args:
            raw: Full enriched movie dict from get_movie_detail().

        Returns:
            Dict matching the MovieDetailResponse Pydantic schema.
        """
        release = (raw.get("release_date", "") or "")

        # ── Images (from append_to_response=images) ─────────────────────────
        poster_url   = self._best_poster(raw)
        backdrop_url = self._best_backdrop(raw)

        # ── Video (prefer KinoCheck Trailer, fallback to TMDB Trailer-only) ──
        # Detail page = full trailer, NOT a clip
        movie_id = raw.get("id", 0)
        title    = raw.get("title", "")
        video_url = (
            self.get_trailer_url_for_id(movie_id, title=title)
            or self.extract_video_url(raw, trailer_only=True)   # TMDB fallback, trailers only
        )


        # ── Genres ───────────────────────────────────────────────────────────
        genres = [g["name"] for g in raw.get("genres", [])]

        # ── Credits: Director (from append_to_response=credits) ──────────────
        crew = raw.get("credits", {}).get("crew", [])
        directors = [p["name"] for p in crew if p.get("job") == "Director"]
        director = directors[0] if directors else None

        # ── Credits: Cast (top 10) ────────────────────────────────────────────
        cast_raw = raw.get("credits", {}).get("cast", [])[:10]
        cast = []
        for member in cast_raw:
            cast.append({
                "name":         member.get("name", ""),
                "character":    member.get("character", ""),
                "profile_path": self._profile_url(member.get("profile_path")),
            })

        return {
            "tmdb_id":      raw.get("id", 0),
            "title":        raw.get("title", "Unknown"),
            "year":         release[:4] if release else "N/A",
            "overview":     raw.get("overview", "") or "",
            "tagline":      raw.get("tagline") or None,
            "poster_path":  poster_url,
            "backdrop_path": backdrop_url,
            "trailer_url":  video_url,
            "rating":       round(raw.get("vote_average", 0.0), 1),
            "vote_count":   raw.get("vote_count", 0),
            "runtime":      raw.get("runtime") or None,
            "genres":       genres,
            "director":     director,
            "cast":         cast,
        }

    # ─── Private Cache Helpers ────────────────────────────────────────────────

    def _get_from_cache(self, cache_key: str):
        """Returns cached data if it exists and hasn't expired. Else returns None."""
        now = datetime.now(timezone.utc)
        entry = (
            self.db.query(TMDBCache)
            .filter(TMDBCache.cache_key == cache_key)
            .first()
        )
        if entry and entry.expires_at:
            expires = entry.expires_at
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=timezone.utc)
            if expires > now:
                try:
                    return json.loads(entry.response_data)
                except Exception:
                    return None
        return None

    def _save_to_cache(self, cache_key: str, data) -> None:
        """Upserts data into the PostgreSQL tmdb_cache table with a 6-hour TTL.
        Uses SELECT-then-UPDATE to avoid UniqueViolation under concurrent requests.
        """
        now        = datetime.now(timezone.utc)
        expires    = now + timedelta(hours=CACHE_TTL_HOURS)
        serialized = json.dumps(data)
        try:
            existing = (
                self.db.query(TMDBCache)
                .filter(TMDBCache.cache_key == cache_key)
                .first()
            )
            if existing:
                existing.response_data = serialized
                existing.cached_at     = now
                existing.expires_at    = expires
            else:
                entry = TMDBCache(
                    cache_key=cache_key,
                    response_data=serialized,
                    cached_at=now,
                    expires_at=expires,
                )
                self.db.add(entry)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            # Silently swallow unique violation (race condition between two
            # concurrent requests for the same movie ID) — cache already saved.
            if "UniqueViolation" not in type(e).__name__ and "unique" not in str(e).lower():
                logger.error(f"[TMDBService] Cache save failed for {cache_key}: {e}")

    def _get(self, url: str, params: dict) -> Optional[dict]:
        """Makes a TMDB GET request with a 5-second timeout. Returns None on failure."""
        try:
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"[TMDBService] Request failed: {url} — {e}")
            return None
