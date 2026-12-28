"""Pinch detection from MediaPipe hand landmarks.

Landmark indices follow MediaPipe's 21-point hand model:
https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .geometry import Point, distance

WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_TIP = 12


def hand_size(landmarks: Sequence[Point]) -> float:
    """Wrist to middle-finger knuckle distance, used to make thresholds
    independent of how close the hand is to the camera."""
    return distance(landmarks[WRIST], landmarks[MIDDLE_MCP])


def pinch_ratio(landmarks: Sequence[Point], fingertip: int) -> float:
    """Thumb-tip to fingertip distance divided by hand size."""
    size = hand_size(landmarks)
    if size <= 1e-6:
        return float("inf")
    return distance(landmarks[THUMB_TIP], landmarks[fingertip]) / size


@dataclass
class PinchEvent:
    pressed: bool = False   # pinch just started this frame
    released: bool = False  # pinch just ended this frame
    held: bool = False      # pinch is currently closed


class PinchDetector:
    """Turns a stream of pinch ratios into clean press / release events.

    Uses hysteresis (close below ``press_at``, open again only above
    ``release_at``) so a pinch hovering near the threshold does not fire
    a burst of clicks. ``min_frames`` requires the pinch to be seen on a
    few consecutive frames before it counts, filtering out one-frame
    tracking glitches.
    """

    def __init__(self, press_at: float = 0.25, release_at: float = 0.40, min_frames: int = 2) -> None:
        if press_at >= release_at:
            raise ValueError("press_at must be smaller than release_at")
        if min_frames < 1:
            raise ValueError("min_frames must be >= 1")
        self.press_at = press_at
        self.release_at = release_at
        self.min_frames = min_frames
        self._closed = False
        self._streak = 0

    @property
    def closed(self) -> bool:
        return self._closed

    def reset(self) -> None:
        self._closed = False
        self._streak = 0

    def update(self, ratio: float) -> PinchEvent:
        if not self._closed:
            self._streak = self._streak + 1 if ratio < self.press_at else 0
            if self._streak >= self.min_frames:
                self._closed = True
                self._streak = 0
                return PinchEvent(pressed=True, held=True)
            return PinchEvent()
        if ratio > self.release_at:
            self._closed = False
            return PinchEvent(released=True)
        return PinchEvent(held=True)
