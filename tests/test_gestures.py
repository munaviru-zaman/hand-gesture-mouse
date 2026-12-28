import pytest

from hand_mouse.gestures import INDEX_TIP, PinchDetector, pinch_ratio
from tests.helpers import make_hand


def test_pinch_ratio_scales_with_hand_size():
    hand = make_hand(index_tip=(0.3, 0.62), thumb_tip=(0.3, 0.6))  # 0.02 apart, hand size 0.2
    assert pinch_ratio(hand, INDEX_TIP) == pytest.approx(0.1)


def test_press_needs_consecutive_frames():
    d = PinchDetector(press_at=0.25, release_at=0.4, min_frames=2)
    assert not d.update(0.1).pressed
    assert d.update(0.1).pressed
    assert d.update(0.1).held and not d.update(0.1).pressed  # no repeat clicks while held


def test_single_glitch_frame_is_ignored():
    d = PinchDetector(min_frames=2)
    d.update(0.1)
    d.update(0.9)  # streak broken
    assert not d.update(0.1).pressed


def test_hysteresis_prevents_click_bursts():
    d = PinchDetector(press_at=0.25, release_at=0.4, min_frames=1)
    assert d.update(0.2).pressed
    for r in (0.3, 0.26, 0.35, 0.24):  # hovering near the press threshold
        e = d.update(r)
        assert e.held and not e.pressed
    assert d.update(0.5).released
    assert not d.closed


def test_bad_thresholds():
    with pytest.raises(ValueError):
        PinchDetector(press_at=0.4, release_at=0.3)
