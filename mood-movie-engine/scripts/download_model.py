"""
Download the HuggingFace emotion model to local cache.
Run this ONCE before starting the backend server.

Usage:
    cd mood-movie-engine/backend
    python ../scripts/download_model.py

The model (~329MB) is saved to: ~/.cache/huggingface/hub/
After this script finishes, the server will load from cache instantly.
"""
import sys
import os

# Set HF token from .env for authenticated, faster downloads
from pathlib import Path
env_path = Path(__file__).parent.parent / "backend" / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())

hf_token = os.environ.get("HF_API_KEY", "")
if hf_token:
    os.environ["HF_TOKEN"] = hf_token
    print(f"[OK] Using HF token for authenticated download.")
else:
    print("[--] No HF_API_KEY found in .env — downloading anonymously (slower).")

MODEL_NAME = "j-hartmann/emotion-english-distilroberta-base"

print()
print("=" * 60)
print("  Downloading Emotion Classification Model")
print("=" * 60)
print(f"  Model : {MODEL_NAME}")
print(f"  Size  : ~329 MB")
print(f"  Cache : ~/.cache/huggingface/hub/")
print()
print("  Do NOT close this window. This runs ONCE only.")
print("  After this, the model loads from local cache instantly.")
print()

try:
    from transformers import pipeline
    print("[1/2] Loading tokenizer...")
    classifier = pipeline(
        "text-classification",
        model=MODEL_NAME,
        top_k=None,
        truncation=True,
    )
    print("[2/2] Running quick test...")
    result = classifier("I feel really happy today!")
    emotions = {item["label"]: round(item["score"], 3) for item in result[0]}
    print()
    print(f"  Test result: {emotions}")
    print()
    print("=" * 60)
    print("  [OK] Model downloaded and working!")
    print("  You can now start the backend server.")
    print("=" * 60)

except KeyboardInterrupt:
    print("\n[!!] Download cancelled. Run this script again to resume.")
    sys.exit(1)
except Exception as e:
    print(f"\n[FAIL] Download failed: {e}")
    sys.exit(1)
