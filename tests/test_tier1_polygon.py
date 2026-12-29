"""Tier 1, Pass 1 sprint P7: Newton's polygon, a passage from kicks to a force (Principia, Book I, Prop. 1). A body
kicked toward the centre at n equal intervals moves on a polygon; the gap of each side from the circle lies within its
first-order model error R(ωΔt)²/8, and the triangles from the centre to the sides are equal (Kepler's second law).
"""

import pytest

from mathematics.core.quantity import METRE, SECOND, decimal
from physics.kinematics.polygon import polygon_gap, polygon_model_error, polygon_path, polygon_vertices
from mathematics.geometry.vector import Vector2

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


def test_the_polygon_closes_at_the_period_and_its_turn_repeats_on_the_same_sides():
    period = decimal("8", SECOND)
    path = polygon_path(ORIGIN, decimal("10", METRE), period, 4)
    vertices = polygon_vertices(ORIGIN, decimal("10", METRE), 4)
    closed = path.state(period).r  # the fourth side ends on the first vertex: the polygon is closed
    assert (closed - vertices[0]).components[0].value == pytest.approx(0.0, abs=1e-9)
    assert (closed - vertices[0]).components[1].value == pytest.approx(0.0, abs=1e-9)
    one_turn = path.state(decimal("1", SECOND)).r  # the first side, a second in
    again = path.state(period + decimal("1", SECOND)).r  # the first side again, a turn later
    assert (again - one_turn).components[0].value == pytest.approx(0.0, abs=1e-9)
    assert (again - one_turn).components[1].value == pytest.approx(0.0, abs=1e-9)
    past = path.state(decimal("7.5", SECOND)).r  # the last side, half a second before the period's end
    assert all(abs(c.value) <= 10.0 + 1e-9 for c in past.components)  # on the polygon, inside the circle


def test_the_path_readout_reads_the_taxicab_speed_of_the_scene_as_10_m_per_s():
    # Stop 1 review (TAXICAB_CIRCLE): the readout reads the scene's norm (A1.26), so |v_x| + |v_y| = 10 m/s
    from mathematics.core.quantity import SECOND, decimal
    from simulation.mixins import prescribed
    from simulation.scene import Scene

    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_norm("manhattan")  # A1.26 bent: a speed is |v_x| + |v_y|
    centre = ORIGIN
    stone = polygon_path(centre, decimal("10", METRE), decimal("8", SECOND), 4)
    scene.add_path("Stone", stone, pole=centre)
    rows = prescribed.rows(scene, lambda q: q)  # figure is the identity: the readout's quantities
    speed = rows[0]["speed"]
    assert speed.value == pytest.approx(10.0, abs=1e-9)  # a side: (-5, 5) m/s, |-5| + |5| = 10 m/s
