import pytest

from hand_mouse.geometry import distance, map_to_screen


def test_distance():
    assert distance((0, 0), (3, 4)) == 5


def test_center_maps_to_screen_center():
    assert map_to_screen((0.5, 0.5), (1921, 1081)) == (960, 540)


def test_margin_edges_reach_screen_edges():
    assert map_to_screen((0.15, 0.15), (1920, 1080), margin=0.15) == (0, 0)
    assert map_to_screen((0.85, 0.85), (1920, 1080), margin=0.15) == (1919, 1079)


def test_outside_active_area_is_clamped():
    assert map_to_screen((0.0, 1.0), (1920, 1080), margin=0.15) == (0, 1079)


def test_bad_margin():
    with pytest.raises(ValueError):
        map_to_screen((0.5, 0.5), (100, 100), margin=0.5)
