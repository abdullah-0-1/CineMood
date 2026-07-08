"""
Movies routes for the Mood Movie Engine.
GET /movies/trending   — PUBLIC  — trending movies from TMDB
GET /movies/discover   — PUBLIC  — trending movies+trailers from TMDB (replaces KinoCheck)
GET /movies/prefetch   — PROTECTED — batch prefetch for lazy-load buffer
GET /movies/{movie_id} — PUBLIC  — full movie detail page

IMPORTANT: /trending, /discover, /prefetch MUST be registered before /{movie_id}
to prevent string paths being parsed as integer movie_id values.
"""
import logging
import urllib.parse
import concurrent.futures

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.postgres import get_db
from app.models.user import User
from app.schemas.movie import MovieDetailResponse, MovieItem
from app.services.tmdb_service import TMDBService

logger = logging.getLogger(__name__)
router = APIRouter()

# TMDB genre name → genre ID mapping
TMDB_GENRE_IDS: dict[str, int] = {
    "Action":           28,
    "Comedy":           35,
    "Drama":            18,
    "Thriller":         53,
    "Horror":           27,
    "Animation":        16,
    "Mystery":          9648,
    "Fantasy":          14,
    "Science Fiction":  878,
    "Romance":          10749,
    "Adventure":        12,
    "Crime":            80,
    "Family":           10751,
    "Documentary":      99,
}


@router.get("/trending", response_model=list[MovieItem])
def get_trending(db: Session = Depends(get_db)):
    """Returns this week's trending movies from TMDB. PUBLIC."""
    tmdb = TMDBService(db)
    raw_list = tmdb.get_trending()
    movies = []
    for raw in raw_list[:20]:
        video_url = tmdb.get_video_url_for_id(raw.get("id", 0), title=raw.get("title", ""))
        item = tmdb.build_movie_item(raw, video_url=video_url)
        movies.append(MovieItem(**item))
    return movies


@router.get("/discover")
def get_discover(
    genres: str = Query(None, description="Genre name, e.g. 'Action'"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    """
    Returns trending movies with their official YouTube trailers for the Discover page.
    Powered by TMDB — trailers are official studio uploads, available worldwide.
    Optional genre filter. PUBLIC — no authentication required.

    Each result includes:
      - tmdb_id, title, poster_path, backdrop_path, rating, year
      - youtube_key: YouTube video key (for thumbnail/watch link)
      - youtube_watch_url: Full youtube.com/watch?v=KEY URL
    """
    tmdb = TMDBService(db)

    # Resolve genre name → TMDB genre IDs
    genre_ids = []
    if genres and genres != "All":
        gid = TMDB_GENRE_IDS.get(genres)
        if gid:
            genre_ids = [gid]

    # Fetch movie stubs from TMDB discover
    raw_stubs = tmdb.fetch_movies_by_genres(genre_ids, page=page) if genre_ids else tmdb.get_trending()

    # Fetch full detail (including videos) for top 18 in parallel
    def _fetch_detail(stub):
        tid = stub.get("id")
        if not tid:
            return None
        try:
            return tmdb.get_movie_detail(tid)
        except Exception:
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        details = list(pool.map(_fetch_detail, raw_stubs[:18]))

    results = []
    for raw in details:
        if not raw:
            continue
        tid = raw.get("id")

        # Extract best YouTube trailer key from TMDB videos
        videos_data = raw.get("videos", {}).get("results", [])
        yt_videos = [v for v in videos_data if v.get("site") == "YouTube" and v.get("key")]

        # Priority: official Trailer > Teaser > any video
        yt_key = None
        for vtype in ["Trailer", "Teaser", "Clip", "Featurette"]:
            for v in yt_videos:
                if v.get("type") == vtype:
                    yt_key = v["key"]
                    break
            if yt_key:
                break
        if not yt_key and yt_videos:
            yt_key = yt_videos[0]["key"]

        poster = f"https://image.tmdb.org/t/p/w500{raw['poster_path']}" if raw.get("poster_path") else None
        backdrop = f"https://image.tmdb.org/t/p/w780{raw['backdrop_path']}" if raw.get("backdrop_path") else None
        year = (raw.get("release_date") or "")[:4]

        results.append({
            "tmdb_id":          tid,
            "title":            raw.get("title", ""),
            "poster_path":      poster,
            "backdrop_path":    backdrop,
            "rating":           round(raw.get("vote_average", 0), 1),
            "year":             year,
            "youtube_key":      yt_key,
            "youtube_watch_url": f"https://www.youtube.com/watch?v={yt_key}" if yt_key else None,
            # Fallback search URL if no trailer found
            "youtube_search_url": f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(raw.get('title','') + ' ' + year + ' official trailer')}",
        })

    return {"videos": results, "page": page, "genres": genres}


@router.get("/search")
def search_movies(
    q: str = Query(..., min_length=1, description="Search query string"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    """
    Searches TMDB for movies matching the query string.
    Uses TMDB's native search index — sub-200ms, covers 500k+ titles.
    Returns up to 12 results per page. PUBLIC — no auth required.
    """
    tmdb = TMDBService(db)
    cache_key = f"search_q_{q.lower().strip()[:80]}_p{page}"
    cached = tmdb._get_from_cache(cache_key)
    if cached is not None:
        return {"results": cached, "query": q, "page": page}

    data = tmdb._get("https://api.themoviedb.org/3/search/movie", {
        "api_key": tmdb.api_key,
        "query": q,
        "page": page,
        "language": "en-US",
        "include_adult": False,
    })
    raw_list = (data or {}).get("results", [])[:12]

    results = []
    for raw in raw_list:
        poster = f"https://image.tmdb.org/t/p/w342{raw['poster_path']}" if raw.get("poster_path") else None
        results.append({
            "tmdb_id":   raw.get("id"),
            "title":     raw.get("title", ""),
            "poster_path": poster,
            "year":      (raw.get("release_date") or "")[:4],
            "rating":    round(raw.get("vote_average", 0), 1),
            "overview":  (raw.get("overview") or "")[:200],
        })

    tmdb._save_to_cache(cache_key, results)
    return {"results": results, "query": q, "page": page}


@router.get("/prefetch", response_model=list[MovieItem])
def prefetch_movies(
    ids: str = Query(..., description="Comma-separated TMDB movie IDs"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Batch-fetches enriched movie data for multiple TMDB IDs.
    PROTECTED — requires JWT.
    Used by the useMoodPlayer hook's 3-video prefetch buffer (FR-04).
    Query param: ?ids=123,456,789
    """
    try:
        id_list = [int(i.strip()) for i in ids.split(",") if i.strip()]
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="ids must be a comma-separated list of integers."
        )

    tmdb = TMDBService(db)
    results = []
    for tmdb_id in id_list[:10]:
        raw = tmdb.get_movie_detail(tmdb_id)
        if raw:
            video_url = tmdb.extract_video_url(raw)
            item = tmdb.build_movie_item(raw, video_url=video_url)
            results.append(MovieItem(**item))
    return results


@router.get("/{movie_id}", response_model=MovieDetailResponse)
def get_movie_detail(movie_id: int, db: Session = Depends(get_db)):
    """
    Returns full movie detail for the MovieDetailPage.
    PUBLIC — no authentication required.
    Uses single enriched TMDB call (credits + videos + images).
    """
    tmdb = TMDBService(db)
    raw  = tmdb.get_movie_detail(movie_id)
    if not raw:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with TMDB ID {movie_id} not found."
        )
    detail = tmdb.build_detail_response(raw)
    return MovieDetailResponse(**detail)
