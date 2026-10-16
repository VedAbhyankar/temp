"""Tier 1, Pass 1 sprint P7: Newton's polygon, a passage from kicks to a force (Principia, Book I, Prop. 1). A body
kicked toward the centre at n equal intervals moves on a polygon; the gap of each side from the circle lies within its
first-order model error R(ωΔt)²/8, and the triangles from the centre to the sides are equal (Kepler's second law).
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, decimal
from engine.tier1_vectors.polygon import polygon_gap, polygon_model_error, polygon_vertices
from engine.tier1_vectors.vector import Vector2

RADIUS = decimal("384400000", METRE)  # the Moon's circle of P1, as the record prints it
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)


def test_each_gap_lies_within_its_model_error_and_the_gap_falls_as_one_over_n_squared():
    for n in (6, 12, 24, 48):
        gap, error = polygon_gap(RADIUS, n), polygon_model_error(RADIUS, n)
        assert gap.upper <= error.upper and gap.value <= error.value, n
    ratio = polygon_gap(RADIUS, 24).value / polygon_gap(RADIUS, 48).value
    assert ratio == pytest.approx(4.0, rel=1e-2)


def test_the_triangles_from_the_centre_to_the_sides_all_have_one_area():
    for n in (6, 12, 24, 48):
        vertices = polygon_vertices(ORIGIN, RADIUS, n)
        areas = [
            abs(vertices[k][0].value * vertices[(k + 1) % n][1].value
                - vertices[k][1].value * vertices[(k + 1) % n][0].value) / 2.0
            for k in range(n)
        ]
        assert all(abs(area - areas[0]) <= 1e-9 * areas[0] for area in areas), n
