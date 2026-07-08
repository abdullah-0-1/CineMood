"""
GeminiService: Uses Google Gemini to generate contextually appropriate movie title suggestions
based on the user's detected emotion.

This mirrors the Assignment 2 notebook approach:
  1. HuggingFace detects emotion label
  2. Gemini receives emotion + user text and returns 6 real movie titles
  3. Backend searches TMDB by title to get full movie data

This gives far better recommendations than genre-tag matching because Gemini understands
emotional nuance — e.g. for "fear" it recommends comforting movies, not horror.
"""
import json
import logging
import time

from google import genai
from google.genai import types

from app.core.config import settings

logger = logging.getLogger(__name__)

# Emotional intent instructions — same as Assignment 2 notebook
MOOD_INTENT = {
    "joy":      "The user is happy and energetic. Recommend fun, adventurous, or exciting movies that match their high energy.",
    "sadness":  "The user is feeling sad. Recommend uplifting, feel-good, or heartwarming movies that will genuinely cheer them up. Do not recommend sad or dark films.",
    "anger":    "The user is angry or frustrated. Recommend calming, funny, or light-hearted movies to help them decompress.",
    "fear":     "The user is anxious or scared. Recommend soothing, comforting, wholesome movies. Absolutely avoid horror or thrillers.",
    "surprise": "The user is overwhelmed or surprised. Recommend engaging but easy-to-follow movies with satisfying feel-good endings.",
    "disgust":  "The user feels disgusted or uncomfortable. Recommend wholesome, uplifting, or genuinely funny movies.",
    "neutral":  "The user is in a neutral mood. Recommend critically acclaimed, thought-provoking movies.",
}

# Models to try in order (matches notebook)
MODELS_TO_TRY = ["gemini-2.5-flash", "gemini-2.0-flash"]

# Hard fallback — used only if Gemini is completely unreachable
FALLBACK_TITLES = [
    "Inception", "The Truman Show", "Everything Everywhere All At Once",
    "Eternal Sunshine of the Spotless Mind", "Arrival", "Interstellar",
]


class GeminiService:
    """
    Wraps the Google Gemini API to generate emotion-aware movie title recommendations.
    Uses the same `google-genai` SDK and prompt design as Assignment 2.
    """

    _client = None   # Lazy singleton

    @classmethod
    def _get_client(cls):
        if cls._client is None:
            cls._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        return cls._client

    def get_movie_titles(self, user_text: str, emotion: str, seen_titles: list[str] = None) -> list[str]:
        """
        Asks Gemini to suggest 6 real movie titles that match the user's emotional state.

        Args:
            user_text:    Raw text from the user describing their mood.
            emotion:      Dominant emotion detected by HuggingFace (e.g. "sadness").
            seen_titles:  Optional list of titles already shown — Gemini will avoid them.

        Returns:
            List of 6 movie title strings. Falls back to FALLBACK_TITLES on total failure.
        """
        intent = MOOD_INTENT.get(emotion.lower(), MOOD_INTENT["neutral"])
        avoid_clause = ""
        if seen_titles:
            avoid_clause = f"\nIMPORTANT: Do NOT suggest any of these already-shown titles: {', '.join(seen_titles[:20])}."

        prompt = (
            f"The user is feeling {emotion}. Context: {intent}\n"
            f"User text: \"{user_text}\"\n"
            f"Provide exactly 6 real, well-known movie titles that match this specific emotional nuance."
            f"{avoid_clause}"
        )

        client = self._get_client()

        for model_id in MODELS_TO_TRY:
            for attempt in range(3):
                try:
                    response = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=list[str],
                        ),
                    )
                    titles = response.parsed
                    if isinstance(titles, list) and titles:
                        logger.info(f"[GeminiService] Got {len(titles)} titles for emotion={emotion}: {titles}")
                        return titles
                except Exception as e:
                    err_str = str(e)
                    if any(code in err_str for code in ["503", "UNAVAILABLE", "429", "quota"]):
                        wait = (attempt + 1) * 2
                        logger.warning(f"[GeminiService] {model_id} busy (attempt {attempt+1}). Waiting {wait}s...")
                        time.sleep(wait)
                    else:
                        logger.error(f"[GeminiService] Error with {model_id}: {e}")
                        break  # Non-retryable error, try next model

        logger.warning("[GeminiService] All models failed — using fallback titles.")
        return FALLBACK_TITLES.copy()
