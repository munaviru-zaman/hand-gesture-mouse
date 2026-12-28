"""Downloads MediaPipe's hand landmark model on first run."""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
DEFAULT_MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "hand_landmarker.task"


def ensure_model(path: Path = DEFAULT_MODEL_PATH) -> Path:
    """Return the model path, downloading the file (about 7.5 MB) if it is missing."""
    path = Path(path)
    if path.exists() and path.stat().st_size > 0:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    print(f"Downloading hand landmark model to {path} ...", file=sys.stderr)
    urllib.request.urlretrieve(MODEL_URL, tmp)
    tmp.replace(path)
    return path
