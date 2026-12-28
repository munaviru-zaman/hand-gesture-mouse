from hand_mouse.controller import GestureController
from tests.helpers import make_hand

SCREEN = (1920, 1080)
OPEN = dict(thumb_tip=(0.3, 0.75), middle_tip=(0.7, 0.4))


def test_no_hand_does_nothing():
    c = GestureController(SCREEN)
    a = c.process(None)
    assert a.move_to is None and a.click is None


def test_index_finger_moves_pointer():
    c = GestureController(SCREEN, smoothing=1.0)
    a = c.process(make_hand(index_tip=(0.5, 0.5), **OPEN))
    assert a.move_to == (960, 540) and a.click is None


def test_thumb_index_pinch_left_clicks_and_freezes_pointer():
    c = GestureController(SCREEN, smoothing=1.0)
    c.process(make_hand(index_tip=(0.5, 0.5), **OPEN))
    pinch = make_hand(index_tip=(0.5, 0.5), thumb_tip=(0.5, 0.51), middle_tip=(0.7, 0.4))
    first, second = c.process(pinch), c.process(pinch)
    assert first.move_to is None and second.move_to is None  # pointer frozen while pinching
    assert [first.click, second.click] == [None, "left"]     # fires once, after 2 frames
    assert c.process(pinch).click is None                    # holding does not repeat


def test_thumb_middle_pinch_right_clicks():
    c = GestureController(SCREEN)
    pinch = make_hand(index_tip=(0.5, 0.3), thumb_tip=(0.6, 0.5), middle_tip=(0.6, 0.51))
    clicks = [c.process(pinch).click for _ in range(3)]
    assert clicks == [None, "right", None]


def test_losing_the_hand_resets_state():
    c = GestureController(SCREEN, smoothing=0.1)
    c.process(make_hand(index_tip=(0.2, 0.2), **OPEN))
    c.process(None)
    a = c.process(make_hand(index_tip=(0.5, 0.5), **OPEN))
    assert a.move_to == (960, 540)  # no slow glide from the old position
