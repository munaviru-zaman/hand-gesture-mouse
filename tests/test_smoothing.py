import pytest

from hand_mouse.smoothing import PointerSmoother


def test_first_point_is_taken_as_is():
    s = PointerSmoother(alpha=0.5)
    assert s.update((100, 100)) == (100, 100)


def test_moves_part_of_the_way():
    s = PointerSmoother(alpha=0.5, dead_zone=0)
    s.update((0, 0))
    assert s.update((100, 0)) == (50, 0)
    assert s.update((100, 0)) == (75, 0)


def test_dead_zone_ignores_jitter():
    s = PointerSmoother(alpha=0.5, dead_zone=5)
    s.update((100, 100))
    assert s.update((104, 100)) == (100, 100)  # would move 2px -> ignored


def test_converges_to_target():
    s = PointerSmoother(alpha=0.3, dead_zone=0)
    s.update((0, 0))
    for _ in range(60):
        x, y = s.update((500, 300))
    assert x == pytest.approx(500, abs=0.01) and y == pytest.approx(300, abs=0.01)


def test_reset():
    s = PointerSmoother(alpha=0.1)
    s.update((0, 0))
    s.reset()
    assert s.update((200, 200)) == (200, 200)


@pytest.mark.parametrize("alpha", [0, -0.1, 1.5])
def test_bad_alpha(alpha):
    with pytest.raises(ValueError):
        PointerSmoother(alpha=alpha)
