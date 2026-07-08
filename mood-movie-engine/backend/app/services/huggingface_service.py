"""
HuggingFaceService: Local emotion classification using the transformer pipeline.
Implements FR-01: Text-to-Emotion NLP classification.

The model j-hartmann/emotion-english-distilroberta-base is loaded LOCALLY
(~329MB download on first run, then cached in ~/.cache/huggingface/).
It runs entirely on the local machine — no API call is made per request.

The singleton pattern (_classifier class variable) ensures the heavy model
loading only happens ONCE when the server starts, not on every request.
"""
import logging
import time

from transformers import pipeline

logger = logging.getLogger(__name__)


class HuggingFaceService:
    """
    Wraps the Hugging Face emotion classification pipeline.
    Loaded once as a class-level singleton. Handles timeout and fallback
    per the SRS alternate flow (Section 3.1: Use Case 1, Alternate Flow).
    """

    _classifier = None  # Lazy-loaded — set on first call to _get_classifier()

    @classmethod
    def _get_classifier(cls):
        """
        Loads the emotion classifier pipeline on first call and caches it.
        Model: j-hartmann/emotion-english-distilroberta-base
        Labels: anger, disgust, fear, joy, neutral, sadness, surprise
        """
        if cls._classifier is None:
            logger.info("[HuggingFaceService] Loading emotion model... (first-time download may take a minute)")
            cls._classifier = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None,      # Return scores for ALL emotion labels
                truncation=True, # Truncate inputs longer than model's max tokens
            )
            logger.info("[HuggingFaceService] Model loaded successfully.")
        return cls._classifier

    def classify_emotion(self, text: str, timeout_seconds: int = 5) -> dict:
        """
        Classifies the dominant emotion in the given text.

        Args:
            text: The user's raw mood input string.
            timeout_seconds: Max seconds to wait before using fallback.

        Returns:
            Dict mapping emotion labels to confidence scores.
            Example: {"anger": 0.72, "joy": 0.12, "fear": 0.08, ...}

        Implements the fallback behavior from SRS Use Case 1 Alternate Flow:
            If the model fails within 3 seconds, return {neutral: 1.0}
            and let the DecompressionEngine use its default tags.
        """
        start = time.time()
        try:
            classifier = self._get_classifier()
            results = classifier(text)

            # Check if classification itself took too long
            if time.time() - start > timeout_seconds:
                logger.warning("[HuggingFaceService] Classification timed out. Using fallback.")
                return self.handle_fallback()

            # results[0] is a list of {"label": str, "score": float} dicts
            emotion_dict = {
                item["label"].lower(): round(item["score"], 4)
                for item in results[0]
            }
            logger.info(f"[HuggingFaceService] Classified: {emotion_dict}")
            return emotion_dict

        except Exception as e:
            logger.error(f"[HuggingFaceService] Error during classification: {e}")
            return self.handle_fallback()

    def handle_fallback(self) -> dict:
        """
        Returns a safe default emotion dict when the model is unavailable.
        Triggers the SRS decompression fallback: neutral → drama/adventure/comedy.
        """
        return {"neutral": 1.0}
