"""Pure geometry helpers. No camera, screen or MediaPipe needed, so they are easy to test."""

from __future__ import annotations

import math
from typing import Tuple

Point = Tuple[float, float]


def distance(a: Point, b: Point) -> float:
    """Euclidean distance between two 2D points."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def map_to_screen(
    point: Point,
    screen_size: Tuple[int, int],
    margin: float = 0.15,
) -> Tuple[int, int]:
    """Map a normalised camera point (0..1, 0..1) to screen pixels.

    Only the inner part of the camera frame is used (``margin`` is cut from
    every side). That way you can reach the screen edges without moving your
    hand to the very edge of the camera view, where tracking gets unreliable.
    """
    if not 0.0 <= margin < 0.5:
        raise ValueError("margin must be in [0, 0.5)")
    width, height = screen_size
    span = 1.0 - 2.0 * margin
    nx = clamp((point[0] - margin) / span, 0.0, 1.0)
    ny = clamp((point[1] - margin) / span, 0.0, 1.0)
    return round(nx * (width - 1)), round(ny * (height - 1))
