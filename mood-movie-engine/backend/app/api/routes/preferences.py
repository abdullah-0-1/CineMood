import logging
import threading

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import get_current_user
from app.db.postgres import get_db
from app.db.neo4j_driver import Neo4jDriver
from app.models.user import User
from app.models.user_preference import UserPreference
from app.services.tmdb_service import TMDBService

logger = logging.getLogger(__name__)
router = APIRouter()

GRAPH_RECS_DEFAULT_LIMIT = 25
GRAPH_RECS_MAX_LIMIT = 50


def _sync_raw_to_graph_bg(tmdb_raw: dict) -> None:
    """
    Background thread: syncs already-fetched TMDB movie detail to Neo4j.
    No DB connection needed — raw dict is passed directly.
    """
    tmdb_id = tmdb_raw.get("id", "?")
    try:
        Neo4jDriver.sync_movie_to_graph(tmdb_raw)
        logger.info(f"[Preferences] Graph sync complete for tmdb_id={tmdb_id}")
    except Exception as e:
        logger.error(f"[Preferences] Background graph sync failed for tmdb_id={tmdb_id}: {e}")


def _toggle_preference(
    tmdb_id: int,
    action: str,
    current_user: User,
    db: Session,
) -> dict:
    """
    Generic toggle helper for LIKE and WATCHLIST.
    Saves to PostgreSQL and mirrors the relationship in Neo4j.
    When adding: fetches TMDB detail inline (cached → instant), then syncs
    genres/actors/directors to Neo4j in a background thread.
    Returns status dict indicating whether the action was added or removed.
    """
    existing = (
        db.query(UserPreference)
        .filter_by(user_id=current_user.id, tmdb_id=tmdb_id, action=action)
        .first()
    )

    if existing:
        # Already exists — remove it (toggle off)
        db.delete(existing)
        db.commit()
        Neo4jDriver.toggle_relationship(current_user.id, tmdb_id, action)
        return {"tmdb_id": tmdb_id, "action": action, "status": "removed"}
    else:
        # Doesn't exist — add it (toggle on)
        pref = UserPreference(user_id=current_user.id, tmdb_id=tmdb_id, action=action)
        db.add(pref)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already saved.")

        # Mirror user→movie relationship in Neo4j (fast, inline)
        Neo4jDriver.toggle_relationship(current_user.id, tmdb_id, action)

        # Fetch full TMDB detail NOW (uses existing session + in-memory cache → ~0ms)
        # then sync genres/actors/directors to Neo4j in a background thread
        try:
            tmdb = TMDBService(db)
            tmdb_raw = tmdb.get_movie_detail(tmdb_id)
            if tmdb_raw:
                t = threading.Thread(
                    target=_sync_raw_to_graph_bg,
                    args=(tmdb_raw,),
                    daemon=True,
                )
                t.start()
                logger.info(f"[Preferences] Started graph sync thread for tmdb_id={tmdb_id}")
            else:
                logger.warning(f"[Preferences] No TMDB data for tmdb_id={tmdb_id} — skipping graph sync")
        except Exception as e:
            logger.error(f"[Preferences] Failed to start graph sync for tmdb_id={tmdb_id}: {e}")

        return {"tmdb_id": tmdb_id, "action": action, "status": "added"}


@router.post("/like/{tmdb_id}")
def toggle_like(
    tmdb_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Toggles a LIKE on a movie.
    Calling twice on the same movie removes the like.
    Persisted to PostgreSQL and mirrored in Neo4j graph.
    """
    return _toggle_preference(tmdb_id, "LIKED", current_user, db)


@router.post("/watchlist/{tmdb_id}")
def toggle_watchlist(
    tmdb_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Toggles a WATCHLIST entry on a movie.
    Calling twice on the same movie removes it from the watchlist.
    Persisted to PostgreSQL and mirrored in Neo4j graph.
    """
    return _toggle_preference(tmdb_id, "WATCHLIST", current_user, db)


@router.get("/")
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Returns all liked and watchlisted movies for the current user.
    Fetches full movie details from TMDB for each saved tmdb_id.
    """
    prefs = (
        db.query(UserPreference)
        .filter_by(user_id=current_user.id)
        .order_by(UserPreference.created_at.desc())
        .all()
    )

    likes     = [p.tmdb_id for p in prefs if p.action == "LIKED"]
    watchlist = [p.tmdb_id for p in prefs if p.action == "WATCHLIST"]

    # Enrich with TMDB data
    tmdb = TMDBService(db)
    def enrich(tmdb_ids: list[int]) -> list[dict]:
        results = []
        for tid in tmdb_ids[:20]:  # Cap at 20 to avoid slow response
            raw = tmdb.get_movie_detail(tid)
            if raw:
                item = tmdb.build_movie_item(
                    raw,
                    video_url=tmdb.extract_video_url(raw),
                )
                results.append(item)
        return results

    return {
        "likes":     enrich(likes),
        "watchlist": enrich(watchlist),
        "counts": {
            "likes":     len(likes),
            "watchlist": len(watchlist),
        },
    }


@router.get("/status/{tmdb_id}")
def get_movie_status(
    tmdb_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Returns like/watchlist status for a single movie (for UI toggle state).
    Called when opening the MoodPlayer or MovieDetail page.
    """
    liked = db.query(UserPreference).filter_by(
        user_id=current_user.id, tmdb_id=tmdb_id, action="LIKED"
    ).first() is not None

    watchlisted = db.query(UserPreference).filter_by(
        user_id=current_user.id, tmdb_id=tmdb_id, action="WATCHLIST"
    ).first() is not None

    return {"tmdb_id": tmdb_id, "liked": liked, "watchlisted": watchlisted}


@router.get("/recommendations")
def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(GRAPH_RECS_DEFAULT_LIMIT, ge=1, le=GRAPH_RECS_MAX_LIMIT),
):
    """
    Graph-based movie recommendations using Neo4j traversal.
    Returns movies + a reasons dict explaining each recommendation.
    """
    recs = Neo4jDriver.get_graph_recommendations(current_user.id, limit=limit)

    if not recs:
        return {
            "movies": [],
            "reasons": {},
            "message": "Like some movies first to get personalized recommendations!",
        }

    # Build a lookup of liked movie titles from Postgres (fallback for stub Neo4j nodes)
    liked_prefs = (
        db.query(UserPreference)
        .filter_by(user_id=current_user.id, action="LIKED")
        .all()
    )
    tmdb_svc = TMDBService(db)
    liked_titles: dict[int, str] = {}
    for pref in liked_prefs:
        detail = tmdb_svc.get_movie_detail(pref.tmdb_id)
        if detail:
            liked_titles[pref.tmdb_id] = detail.get("title", f"Movie #{pref.tmdb_id}")

    movies = []
    reasons: dict[str, str] = {}

    for rec in recs:
        tid = rec["tmdb_id"]
        raw = tmdb_svc.get_movie_detail(tid)
        if raw:
            item = tmdb_svc.build_movie_item(raw, video_url=tmdb_svc.extract_video_url(raw))
            movies.append(item)

            # Resolve the "because of" title
            because_id    = rec.get("because_of_id")
            because_title = rec.get("because_of_title")   # from Neo4j node property
            if not because_title and because_id:
                # Stub node — look up title from Postgres+TMDB fallback
                because_title = liked_titles.get(because_id, f"movie #{because_id}")
            reasons[str(tid)] = because_title or "your taste"

    return {
        "movies":  movies,
        "reasons": reasons,
        "message": f"Based on {len(recs)} graph connections.",
    }


@router.delete("/clear/{action}")
def clear_preferences(
    action: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Clears ALL likes or ALL watchlist entries for the current user.
    action must be 'likes' or 'watchlist'.

    Deletes from PostgreSQL and removes all matching Neo4j relationships.
    """
    action_map = {"likes": "LIKED", "watchlist": "WATCHLIST"}
    if action not in action_map:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="action must be 'likes' or 'watchlist'",
        )

    db_action = action_map[action]

    # Get all tmdb_ids before deleting (needed for Neo4j cleanup)
    prefs = db.query(UserPreference).filter_by(
        user_id=current_user.id, action=db_action
    ).all()
    tmdb_ids = [p.tmdb_id for p in prefs]

    # Delete from PostgreSQL
    db.query(UserPreference).filter_by(
        user_id=current_user.id, action=db_action
    ).delete()
    db.commit()

    # Remove all relationships from Neo4j
    for tmdb_id in tmdb_ids:
        try:
            Neo4jDriver.toggle_relationship(current_user.id, tmdb_id, db_action)
        except Exception:
            pass  # Best-effort cleanup

    logger.info(f"[Preferences] Cleared {len(tmdb_ids)} {db_action} entries for user={current_user.id}")
    return {"cleared": len(tmdb_ids), "action": action}


@router.post("/backfill-graph")
def backfill_graph(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Hard-syncs Neo4j LIKED/WATCHLIST edges with PostgreSQL (source of truth).

    1. Deletes ALL user preference edges from Neo4j.
    2. Re-MERGEs only what is currently in PostgreSQL.

    Fast and safe — runs inline, returns in < 1s.
    Movie graph data (genres/actors/directors) is enriched separately,
    in a background thread triggered when the user likes each movie.
    """
    prefs = (
        db.query(UserPreference)
        .filter_by(user_id=current_user.id)
        .all()
    )

    # Ensure user node exists
    Neo4jDriver.create_user_node(current_user.id, current_user.username)

    # Step 1: wipe all existing user edges (removes stale unlikes from graph)
    try:
        with Neo4jDriver.get_driver().session() as session:
            session.run(
                "MATCH (u:User {user_id: $uid})-[r:LIKED|WATCHLIST]->() DELETE r",
                uid=current_user.id,
            )
    except Exception as e:
        logger.error(f"[Backfill] Wipe failed: {e}")

    # Step 2: re-MERGE only current PostgreSQL preferences
    synced = 0
    for pref in prefs:
        try:
            with Neo4jDriver.get_driver().session() as session:
                session.run(
                    f"""
                    MERGE (u:User {{user_id: $uid}})
                    MERGE (m:Movie {{tmdb_id: $mid}})
                    MERGE (u)-[:{pref.action}]->(m)
                    """,
                    uid=current_user.id,
                    mid=pref.tmdb_id,
                )
            synced += 1
        except Exception as e:
            logger.error(f"[Backfill] Re-merge failed tmdb_id={pref.tmdb_id}: {e}")

    logger.info(f"[Backfill] Synced {synced}/{len(prefs)} edges for user={current_user.id}")
    return {"synced": synced, "total": len(prefs)}
