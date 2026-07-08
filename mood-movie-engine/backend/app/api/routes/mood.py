"""
Mood analysis route — the core endpoint of the Mood Movie Engine.
Full pipeline: text → HuggingFace emotion → Gemini movie titles → TMDB search → clips
"""
import logging
import random
import concurrent.futures

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.postgres import get_db
from app.models.session import UserSession
from app.models.user import User
from app.schemas.mood import MoodAnalyzeRequest, MoodAnalyzeResponse
from app.schemas.movie import MovieItem
from app.services.decompression_engine import DecompressionEngine
from app.services.gemini_service import GeminiService
from app.services.graph_service import GraphService
from app.services.huggingface_service import HuggingFaceService
from app.services.tmdb_service import TMDBService

logger = logging.getLogger(__name__)
router = APIRouter()

CLIP_PREFETCH_LIMIT = 4

_hf_service    = HuggingFaceService()
_decompression = DecompressionEngine()
_graph         = GraphService()
_gemini        = GeminiService()


@router.post("/analyze", response_model=MoodAnalyzeResponse)
def analyze_mood(
    request: MoodAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Core mood analysis endpoint. Protected — requires valid JWT.

    Pipeline (mirrors Assignment 2 notebook):
      1. HuggingFaceService.classify_emotion(text)  → emotion label
      2. GeminiService.get_movie_titles(text, emotion, seen_titles)
                                                    → 6 specific movie titles
      3. TMDBService.search_movie_by_title()         → full movie objects (parallel)
      4. TMDBService.get_video_url_for_id()          → clips for MoodPlayer
      5. Fallback: GraphService + TMDB discover      → fills gaps if Gemini < 4 results
      6. Persist UserSession → PostgreSQL
    """
    user_text    = request.text
    seen_ids_req = set(request.seen_ids or [])
    is_fallback  = False
    fallback_message = None

    # ── 1. Classify emotion ───────────────────────────────────────────────────
    emotion_dict     = _hf_service.classify_emotion(user_text)
    dominant_emotion = max(emotion_dict, key=emotion_dict.get)
    confidence       = emotion_dict[dominant_emotion]

    if emotion_dict == {"neutral": 1.0} and "neutral" not in user_text.lower():
        is_fallback = True
        fallback_message = "AI is resting — here are some great picks in the meantime."

    # ── 2. Map to genre tags (still needed for fallback) ──────────────────────
    genre_tags = _decompression.map_to_tags(emotion_dict)

    # ── 3. Ask Gemini for 6 specific movie titles ─────────────────────────────
    tmdb_service = TMDBService(db)
    movies: list[MovieItem] = []
    seen_ids: set[int] = set(seen_ids_req)

    clip_budget = CLIP_PREFETCH_LIMIT

    def _maybe_clip(tmdb_id: int, title: str = ""):
        nonlocal clip_budget
        if clip_budget <= 0:
            return None
        clip_budget -= 1
        return tmdb_service.get_video_url_for_id(tmdb_id, title=title)

    try:
        # Pass already-seen titles so Gemini avoids repeating them
        seen_titles = []   # Could resolve seen_ids → titles, but adds latency; skip for now
        gemini_titles = _gemini.get_movie_titles(user_text, dominant_emotion, seen_titles)
        logger.info(f"[MoodRoute] Gemini suggested: {gemini_titles}")

        # ── 4. Fetch TMDB data for each title concurrently (mirrors notebook) ─
        def _fetch(title):
            try:
                return tmdb_service.search_movie_by_title(title)
            except Exception:
                return None

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            raw_results = list(pool.map(_fetch, gemini_titles))

        for raw in raw_results:
            if not raw:
                continue
            tid = raw.get("id")
            if tid and tid not in seen_ids:
                seen_ids.add(tid)
                clip_url  = _maybe_clip(tid, title=raw.get("title", ""))
                item_dict = tmdb_service.build_movie_item(raw, video_url=clip_url)
                movies.append(MovieItem(**item_dict))

        logger.info(f"[MoodRoute] Gemini pipeline returned {len(movies)} movies.")

    except Exception as e:
        logger.error(f"[MoodRoute] Gemini pipeline failed: {e}. Using graph fallback.")
        is_fallback = True
        fallback_message = "AI recommendations unavailable — using graph recommendations."

    # ── 5. Graph + Discover fallback (if Gemini returned < 8 movies) ─────────
    if len(movies) < 8:
        graph_ids = _graph.query_graph(genre_tags, limit_per_tag=20)
        random.shuffle(graph_ids)
        for tmdb_id in graph_ids:
            if len(movies) >= 15:
                break
            if tmdb_id in seen_ids:
                continue
            raw = tmdb_service.get_movie_detail(tmdb_id)
            if raw and raw.get("id") not in seen_ids:
                seen_ids.add(raw["id"])
                clip_url  = _maybe_clip(raw["id"], title=raw.get("title", ""))
                item_dict = tmdb_service.build_movie_item(raw, video_url=clip_url)
                movies.append(MovieItem(**item_dict))

    if len(movies) < 8:
        genre_ids  = _decompression.get_genre_ids(genre_tags)
        raw_list   = tmdb_service.fetch_movies_by_genres(genre_ids, page=random.randint(1, 8))
        random.shuffle(raw_list)
        for raw in raw_list:
            if len(movies) >= 15:
                break
            tid = raw.get("id")
            if tid and tid not in seen_ids:
                seen_ids.add(tid)
                clip_url  = _maybe_clip(tid, title=raw.get("title", ""))
                item_dict = tmdb_service.build_movie_item(raw, video_url=clip_url)
                movies.append(MovieItem(**item_dict))

    # ── 6. Persist session ────────────────────────────────────────────────────
    session_record = UserSession(
        user_id=current_user.id,
        mood_input=user_text,
        detected_emotion=dominant_emotion,
        emotion_scores=emotion_dict,
        genre_tags=genre_tags,
    )
    db.add(session_record)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"[MoodRoute] Failed to save session: {e}")

    return MoodAnalyzeResponse(
        emotion=dominant_emotion,
        confidence=round(confidence, 4),
        emotion_scores=emotion_dict,
        genre_tags=genre_tags,
        movies=movies,
        fallback=is_fallback,
        fallback_message=fallback_message,
    )


@router.get("/history")
def get_mood_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Returns the user's mood session history (last 20). Protected."""
    sessions = (
        db.query(UserSession)
        .filter(UserSession.user_id == current_user.id)
        .order_by(UserSession.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": s.id,
            "mood_input": s.mood_input[:80] + "..." if len(s.mood_input) > 80 else s.mood_input,
            "detected_emotion": s.detected_emotion,
            "genre_tags": s.genre_tags,
            "created_at": s.created_at.isoformat(),
        }
        for s in sessions
    ]
