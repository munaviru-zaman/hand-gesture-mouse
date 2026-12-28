"""Pointer smoothing so the cursor does not shake with every tiny hand tremor."""

from __future__ import annotations

from typing import Optional, Tuple

from .geometry import Point, distance


class PointerSmoother:
    """Exponential moving average with a small dead zone.

    * ``alpha`` (0..1]: how much of each new position is taken. Lower is
      smoother but laggier; 1.0 turns smoothing off.
    * ``dead_zone``: movements smaller than this (in the same units as the
      points, usually pixels) are ignored, so a resting hand keeps the
      pointer perfectly still.
    """

    def __init__(self, alpha: float = 0.25, dead_zone: float = 2.0) -> None:
        if not 0.0 < alpha <= 1.0:
            raise ValueError("alpha must be in (0, 1]")
        if dead_zone < 0:
            raise ValueError("dead_zone must be >= 0")
        self.alpha = alpha
        self.dead_zone = dead_zone
        self._value: Optional[Point] = None

    @property
    def value(self) -> Optional[Point]:
        return self._value

    def reset(self) -> None:
        """Forget the last position, e.g. when the hand leaves the frame."""
        self._value = None

    def update(self, point: Point) -> Tuple[float, float]:
        if self._value is None:
            self._value = (float(point[0]), float(point[1]))
            return self._value
        candidate = (
            self._value[0] + self.alpha * (point[0] - self._value[0]),
            self._value[1] + self.alpha * (point[1] - self._value[1]),
        )
        if distance(candidate, self._value) >= self.dead_zone:
            self._value = candidate
        return self._value
