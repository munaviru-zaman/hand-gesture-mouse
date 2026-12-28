"""Decides what the mouse should do from one frame's hand landmarks.

Kept free of camera and mouse code so the full gesture flow can be unit tested
with made-up landmarks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

from .geometry import Point, map_to_screen
from .gestures import INDEX_TIP, MIDDLE_TIP, PinchDetector, pinch_ratio
from .smoothing import PointerSmoother


@dataclass
class Action:
    move_to: Optional[Tuple[int, int]] = None  # screen pixel to move the pointer to
    click: Optional[str] = None                # "left", "right" or None
    pinching: bool = False                     # left pinch zone, for the on-screen overlay


class GestureController:
    """Index fingertip moves the pointer, thumb+index pinch left-clicks,
    thumb+middle pinch right-clicks.

    While the thumb and index finger are closing in for a click, the pointer
    is frozen, so the click lands where you aimed instead of where the
    finger drifted while pinching.
    """

    def __init__(
        self,
        screen_size: Tuple[int, int],
        margin: float = 0.15,
        smoothing: float = 0.25,
        dead_zone: float = 2.0,
    ) -> None:
        self.screen_size = screen_size
        self.margin = margin
        self.smoother = PointerSmoother(alpha=smoothing, dead_zone=dead_zone)
        self.left = PinchDetector()
        self.right = PinchDetector()

    def reset(self) -> None:
        self.smoother.reset()
        self.left.reset()
        self.right.reset()

    def process(self, landmarks: Optional[Sequence[Point]]) -> Action:
        if not landmarks:
            # Hand left the frame: forget state so nothing jumps when it returns.
            self.reset()
            return Action()

        left_ratio = pinch_ratio(landmarks, INDEX_TIP)
        left = self.left.update(left_ratio)
        right = self.right.update(pinch_ratio(landmarks, MIDDLE_TIP))

        action = Action()
        action.pinching = left.held or left_ratio < self.left.release_at

        if not action.pinching:
            target = map_to_screen(landmarks[INDEX_TIP], self.screen_size, self.margin)
            x, y = self.smoother.update(target)
            action.move_to = (round(x), round(y))

        if left.pressed:
            action.click = "left"
        elif right.pressed:
            action.click = "right"
        return action
