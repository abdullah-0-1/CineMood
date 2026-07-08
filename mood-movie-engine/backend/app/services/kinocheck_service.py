"""
KinocheckService: Curated video/clip sourcing for the Mood Movie Engine.
Primary source for the MoodPlayer Reels feed and Discover page.

KinoCheck partners with 250+ publishers worldwide and often releases
official clips ahead of traditional media outlets. 4K/1080p minimum.
API docs: https://api.kinocheck.com/

Strategy:
  1. For a given TMDB movie ID, query KinoCheck /movies?tmdb_id={id}
  2. Prioritize: Clip → Trailer → Teaser → Featurette
  3. All videos use youtube_video_id for embed — reliable iframe playback
  4. If KinoCheck returns no result or fails → fall back to TMDB videos

VIDEO IMPLEMENTATION OPTIONS:
  Two strategies are provided below. Comment/uncomment to switch.

  OPTION A (ACTIVE): KinoCheck for Vertical Reels — YouTube iframe embed
    Pros: Reliable, no local CPU load, instant HLS playback
    Use when: Default — best for demos and evaluation

  OPTION B (COMMENTED): Native KinoCheck YouTube embed with custom controls
    Pros: More control over UI (no YouTube chrome), fully vertical TikTok style
    To activate: Uncomment Option B block, comment Option A block in extract_best_video()
"""
import logging
from typing import Optional

import requests

from app.core.config import settings

logger = logging.getLogger(__name__)

KINOCHECK_BASE = "https://api.kinocheck.com"
KINOCHECK_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "X-Api-Key": settings.KINOCHECK_API_KEY,
    "X-Api-Host": "api.kinocheck.com",
}

# Category priority for clip selection in Reels/MoodPlayer (short content only)
CLIP_PRIORITY  = ["Clip"]                                        # Reels: clips only
TRAILER_PRIORITY = ["Trailer", "Teaser", "Featurette"]           # Detail: trailers only
FULL_PRIORITY  = ["Clip", "Trailer", "Teaser", "Featurette"]     # Fallback: anything


class KinocheckService:
    """
    Wraps KinoCheck API calls for curated video sourcing.
    All video URLs are YouTube embed URLs (youtube_video_id from KinoCheck).
    """

    def _get(self, endpoint: str, params: dict = None) -> Optional[dict]:
        """Makes a GET request to KinoCheck API. Returns JSON or None on failure."""
        try:
            r = requests.get(
                f"{KINOCHECK_BASE}{endpoint}",
                headers=KINOCHECK_HEADERS,
                params=params or {},
                timeout=5,
            )
            if r.status_code == 200:
                return r.json()
            logger.warning(f"[KinoCheck] {endpoint} returned {r.status_code}")
            return None
        except Exception as e:
            logger.error(f"[KinoCheck] Request failed for {endpoint}: {e}")
            return None

    def extract_best_video(
        self, kc_data: dict, title: str = "", clip_only: bool = False
    ) -> Optional[str]:
        """
        Extracts the best video embed URL from a KinoCheck /movies response.

        Args:
            kc_data:   Full KinoCheck movie response dict.
            title:     Movie title (logging only).
            clip_only: If True, only return Clips — no trailers. Used for the
                       MoodPlayer/Reels feed to keep content short and engaging.
                       If False, falls through to Trailer/Teaser/Featurette.

        Returns:
            YouTube embed URL string, or None.
        """
        if not kc_data:
            return None

        all_videos = kc_data.get("videos", [])
        trailer    = kc_data.get("trailer")  # KinoCheck auto-selected trailer

        # Choose priority list based on mode
        priority = CLIP_PRIORITY if clip_only else FULL_PRIORITY

        # ── OPTION A (ACTIVE): YouTube iframe embed ──────────────────────────
        by_category: dict[str, list] = {}
        for v in all_videos:
            for cat in v.get("categories", []):
                by_category.setdefault(cat, []).append(v)

        for cat in priority:
            vids = by_category.get(cat, [])
            if vids:
                best = max(vids, key=lambda v: int(v.get("views", 0) or 0))
                yt_id = best.get("youtube_video_id")
                if yt_id:
                    logger.info(f"[KinoCheck] Using {cat} {'(clip-only mode)' if clip_only else ''} {yt_id} for '{title}'")
                    return (
                        f"https://www.youtube.com/embed/{yt_id}"
                        f"?autoplay=1&mute=1&rel=0&modestbranding=1&playsinline=1"
                    )

        # For non-clip-only mode: also try the KinoCheck auto-trailer as last resort
        if not clip_only and trailer:
            yt_id = trailer.get("youtube_video_id")
            if yt_id:
                logger.info(f"[KinoCheck] Using auto-trailer {yt_id} for '{title}'")
                return (
                    f"https://www.youtube.com/embed/{yt_id}"
                    f"?autoplay=1&mute=1&rel=0&modestbranding=1&playsinline=1"
                )

        # ── OPTION B (COMMENTED): No-controls YouTube embed ─────────────────
        # To activate Option B: Comment out the OPTION A block above,
        #                       Uncomment the block below.
        # Difference: adds &controls=0&fs=0 to hide YouTube UI chrome entirely.
        #
        # for cat in priority:
        #     vids = by_category.get(cat, [])
        #     if vids:
        #         best = max(vids, key=lambda v: int(v.get("views", 0) or 0))
        #         yt_id = best.get("youtube_video_id")
        #         if yt_id:
        #             return (
        #                 f"https://www.youtube.com/embed/{yt_id}"
        #                 f"?autoplay=1&mute=1&rel=0&modestbranding=1"
        #                 f"&playsinline=1&controls=0&fs=0&iv_load_policy=3"
        #             )
        # ── END OPTION B ────────────────────────────────────────────────────

        return None

    def get_video_for_tmdb_id(
        self, tmdb_id: int, title: str = "", clip_only: bool = False
    ) -> Optional[str]:
        """
        Gets the best curated video URL for a TMDB movie ID.

        Args:
            tmdb_id:   The TMDB movie ID.
            title:     Movie title (logging only).
            clip_only: If True, only return short Clips (for MoodPlayer reels).
                       If False, return best available video (for detail pages).

        Returns:
            YouTube embed URL string or None (caller falls back to TMDB).
        """
        categories = "Clip" if clip_only else "Clip,Trailer,Teaser,Featurette"
        data = self._get("/movies", {
            "tmdb_id": tmdb_id,
            "categories": categories,
            "language": "en",
        })
        if not data:
            return None
        return self.extract_best_video(data, title=title, clip_only=clip_only)

    def get_trending_trailers(
        self,
        genres: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> list[dict]:
        """
        Gets trending trailers from KinoCheck for the Discover page.

        Args:
            genres: Comma-separated genre names (KinoCheck genre format).
                    E.g. "Action,Comedy,Thriller"
            page: Page number for pagination.
            limit: Number of results per page (max 100).

        Returns:
            List of video resource dicts, each containing:
              - youtube_video_id: str
              - title: str
              - thumbnail: str (URL)
              - categories: list[str]
              - views: int
              - resource.tmdb_id: int (if linked to a movie)
        """
        base_params: dict = {"page": page, "limit": limit, "language": "en"}
        if genres:
            base_params["genres"] = genres

        # ── Attempt 1: /movies with trending sort ─────────────────────────
        data = self._get("/movies", {**base_params, "sort": "trending"})
        videos = self._extract_list(data, "/movies?sort=trending")
        if videos:
            return self._normalize_videos(videos)

        # ── Attempt 2: /trailers/trending ──────────────────────────────────
        data2 = self._get("/trailers/trending", base_params)
        videos2 = self._extract_list(data2, "/trailers/trending")
        if videos2:
            return self._normalize_videos(videos2)

        # ── Attempt 3: /trailers root ──────────────────────────────────────
        data3 = self._get("/trailers", base_params)
        videos3 = self._extract_list(data3, "/trailers")
        if videos3:
            return self._normalize_videos(videos3)

        logger.warning(f"[KinoCheck] All trending endpoints returned 0 (page={page}, genres={genres})")
        return []

    def _extract_list(self, data, label: str = "") -> list:
        """Extracts a video list from any KinoCheck response structure.

        KinoCheck returns responses in several formats:
          - A root JSON array:                  [item, item, ...]
          - A dict with a collection key:       {"movies": [...]} or {"data": [...]}
          - A numeric-string-keyed dict:        {"0": item, "1": item, "_metadata": {...}}
            (This is the actual trending format — filter out non-numeric keys)
        """
        if not data:
            return []
        if isinstance(data, list):
            logger.info(f"[KinoCheck] {label}: root list with {len(data)} items")
            return data
        if isinstance(data, dict):
            logger.info(f"[KinoCheck] {label}: response keys = {list(data.keys())[:8]}")

            # ── Named collection key (standard REST) ──────────────────────
            for key in ("movies", "data", "results", "trailers", "videos", "items"):
                if data.get(key):
                    logger.info(f"[KinoCheck] {label}: found {len(data[key])} items under '{key}'")
                    return data[key]

            # ── Numeric-string keys {"0": item, "1": item, "_metadata": ...} ──
            # KinoCheck /trailers/trending returns this format.
            # Extract values whose key is a digit string.
            numeric_items = [v for k, v in data.items() if k.isdigit() and isinstance(v, dict)]
            if numeric_items:
                logger.info(f"[KinoCheck] {label}: extracted {len(numeric_items)} items from numeric keys")
                return numeric_items

            # ── Single-item response ───────────────────────────────────────
            if data.get("youtube_video_id") or data.get("youtubeVideoId"):
                return [data]

        return []

    def _normalize_videos(self, videos: list) -> list[dict]:
        """Normalizes KinoCheck video objects into a consistent format for the frontend."""
        normalized = []
        for v in videos:
            if not isinstance(v, dict):
                continue
            yt_id = v.get("youtube_video_id") or v.get("youtubeVideoId")
            if not yt_id:
                continue
            tmdb_id = (
                v.get("tmdb_id") or v.get("tmdbId") or
                (v.get("resource") or {}).get("tmdb_id") or
                (v.get("resource") or {}).get("tmdbId")
            )
            thumbnail = (
                v.get("thumbnail_url") or v.get("thumbnail") or
                (v.get("thumbnails") or {}).get("medium") or
                f"https://img.youtube.com/vi/{yt_id}/mqdefault.jpg"
            )
            normalized.append({
                "youtube_video_id": yt_id,
                "embed_url": (
                    f"https://www.youtube.com/embed/{yt_id}"
                    f"?autoplay=1&mute=1&rel=0&modestbranding=1&playsinline=1"
                ),
                "title":      v.get("title") or v.get("name") or "Unknown",
                "thumbnail":  thumbnail,
                "categories": v.get("categories") or v.get("category") or [],
                "views":      int(v.get("views") or 0),
                "tmdb_id":    tmdb_id,
            })
        return normalized

    def get_latest_trailers(self, page: int = 1, limit: int = 20) -> list[dict]:
        """Gets the latest released trailers from KinoCheck (secondary source)."""
        params = {"page": page, "limit": limit, "language": "en"}
        data = self._get("/trailers/latest", params)
        raw = self._extract_list(data, "/trailers/latest")
        return self._normalize_videos(raw)

