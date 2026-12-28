"""Builds fake 21-point hands for tests."""


def make_hand(index_tip=(0.5, 0.5), thumb_tip=(0.3, 0.6), middle_tip=(0.55, 0.45)):
    pts = [(0.5, 0.8)] * 21          # every point starts at the wrist position
    pts[0] = (0.5, 0.8)              # wrist
    pts[9] = (0.5, 0.6)              # middle knuckle -> hand size 0.2
    pts[4] = thumb_tip
    pts[8] = index_tip
    pts[12] = middle_tip
    return pts
