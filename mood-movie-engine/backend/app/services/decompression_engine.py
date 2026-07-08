"""
DecompressionEngine: Maps raw emotion scores to TMDB genre tag strings.
Implements FR-02: Post Activity Decompression Logic.

This is pure Python logic — no external calls, no database access.
It sits between HuggingFaceService (emotion dict) and GraphService/TMDBService (genre tags).

Key design decision (per Assignment 3 Design Evaluation):
  Stress and fatigue map to LIGHTHEARTED content (comedy, animation, family),
  NOT to more stressful content. This is the "decompression" concept.
"""
import logging

logger = logging.getLogger(__name__)

# TMDB genre IDs — used when querying TMDB /discover/movie endpoint
TMDB_GENRE_IDS = {
    "comedy":    35,
    "adventure": 12,
    "action":    28,
    "thriller":  53,
    "mystery":   9648,
    "drama":     18,
    "animation": 16,
    "family":    10751,
    "romance":   10749,
    "science fiction": 878,
    "horror":    27,
    "documentary": 99,
}

# Emotion label → list of genre tags
# The HF model outputs: anger, disgust, fear, joy, neutral, sadness, surprise
EMOTION_TO_TAGS: dict[str, list[str]] = {
    "joy":      ["adventure", "action", "comedy"],
    "sadness":  ["drama", "romance", "animation"],    # Uplifting/feel-good content
    "anger":    ["thriller", "action", "mystery"],
    "fear":     ["animation", "family", "comedy"],    # Comforting content — not horror
    "disgust":  ["comedy", "animation", "family"],
    "surprise": ["adventure", "mystery", "thriller"],
    "neutral":  ["drama", "adventure", "comedy"],
    # Decompression aliases for extended stress states (FR-02)
    "stress":   ["comedy", "animation", "family"],
    "fatigue":  ["comedy", "animation", "family"],
    "chill":    ["drama", "romance", "adventure"],
}

# Fallback when no mapping matches
FALLBACK_TAGS = ["drama", "adventure", "comedy"]


class DecompressionEngine:
    """
    Pure-logic service that converts emotion scores into genre tag lists.
    No external dependencies — fully testable in isolation.
    """

    def map_to_tags(self, emotion_dict: dict) -> list[str]:
        """
        Finds the dominant emotion label and maps it to genre tags.
        Applies decompression logic: high-stress emotions → lighthearted content.

        Args:
            emotion_dict: Dict of {emotion_label: confidence_score}
                          from HuggingFaceService.classify_emotion()

        Returns:
            List of genre tag strings (e.g. ["comedy", "animation", "family"])
        """
        if not emotion_dict:
            logger.warning("[DecompressionEngine] Empty emotion dict. Using fallback tags.")
            return self.get_fallback_tags()

        # Find the emotion with the highest confidence score
        dominant = max(emotion_dict, key=emotion_dict.get)
        dominant_lower = dominant.lower()

        # Decompression override: fear and disgust also map to comforting content (FR-02)
        if dominant_lower in ("fear", "disgust"):
            logger.info(f"[DecompressionEngine] Decompression override: {dominant_lower} → comfort content")
            return ["animation", "family", "comedy"]

        tags = EMOTION_TO_TAGS.get(dominant_lower, self.get_fallback_tags())
        logger.info(f"[DecompressionEngine] {dominant_lower} → {tags}")
        return tags

    def get_fallback_tags(self) -> list[str]:
        """Returns safe default genre tags when emotion mapping fails."""
        return FALLBACK_TAGS.copy()

    def get_genre_ids(self, tags: list[str]) -> list[int]:
        """
        Converts string genre tag names to TMDB genre ID integers.
        Used when calling the TMDB /discover/movie endpoint.

        Args:
            tags: List of genre name strings.

        Returns:
            List of corresponding TMDB genre IDs.
        """
        ids = [TMDB_GENRE_IDS[tag] for tag in tags if tag in TMDB_GENRE_IDS]
        logger.info(f"[DecompressionEngine] Genre IDs: {ids}")
        return ids
