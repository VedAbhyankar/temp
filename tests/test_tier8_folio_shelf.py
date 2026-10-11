"""Tier 8, Galileo's folio 116v: a rolling ball leaves a shelf over the table's edge (open).

A ball of radius 1 cm rolls without slipping along a level shelf at 1.84 m/s, the speed a ball
dropped 0.3 m down a ramp reaches (1/2 v^2 = 5/7 g h), and runs over the table's edge onto the
floor 0.7 m below. The engine refuses at the edge: the ball's place has ranges wider than its
radius there, so the corner test of the narrow phase (A7.3) cannot tell whether the centre lies
on the corner, and the spin's range jumps from 0.3 to 190 rad/s at the same moment
(docs/tier_notes/tier8.md, "Galileo's folio 116v"). The test is a strict expected failure until
the edge transition is decided.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from simulation.scene import Scene

TABLE_HEIGHT = 0.7  # m, the shelf's top above the floor
RADIUS = 0.01  # m, the ball's radius
EDGE = 0.6  # m, the table's edge from the ball's start line


def _shelf(v0):
    """A ball rolling at v0 to the right along a level table, its edge at x = EDGE, the floor
    below; rubber on rubber, mu_s = 0.6 and mu_k = 0.5, restitution 0, the Earth's pull."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    table = scene.add_static_body(
        "Table",
        Vector2(Quantity(EDGE / 2 - 0.5, METRE), Quantity(TABLE_HEIGHT / 2, METRE)),
        shapes.Box(Quantity(EDGE + 1.0, METRE), Quantity(TABLE_HEIGHT, METRE)),
    )
    floor = scene.add_static_body(
        "Floor",
        Vector2(Quantity(2.0, METRE), Quantity(-0.5, METRE)),
        shapes.Box(Quantity(10.0, METRE), Quantity(1.0, METRE)),
    )
    speed = Quantity(v0, METRE_PER_SECOND)
    ball = scene.add_rigid_body(
        "Ball",
        Vector2(Quantity(-0.5, METRE), Quantity(TABLE_HEIGHT + RADIUS, METRE)),
        Vector2(speed, Quantity(0.0, METRE_PER_SECOND)),
        decimal("1", KILOGRAM),
        shapes.Ball(Quantity(RADIUS, METRE)),
        omega=Quantity(-v0 / RADIUS, RADIAN_PER_SECOND),
    )
    for body in (table, floor, ball):
        scene.set_surface(body.id, "rubber")
    scene.set_friction("rubber", "rubber", decimal("0.6", DIMENSIONLESS),
                       decimal("0.5", DIMENSIONLESS))  # fmt: skip
    return scene, ball


def test_a_ball_rolling_off_a_table_edge_flies_on_the_parabola_of_a_free_fall():
    """A8.25: the ball leaves the edge at 1.84 m/s with its spin, and at 0.9 s its place lies on
    y = H + R - g x^2 / (2 v^2), the free fall's parabola from the edge, within the step's lag
    of 1/2 g dt t. Its closed-form landing, x = E + v sqrt(2 H / g), lies at about 1.295 m; the
    landing contact itself is not yet run (docs/tier_notes/tier8.md)."""
    scene, ball = _shelf(1.84)
    scene.stop_at_time(decimal("0.9", SECOND))
    scene.run()
    p = ball.particle
    x, y = p.x[0], p.x[1]
    v = p.v[0]
    g = scene.field_at(p.x)[1].value * -1.0  # the planet's pull at the place, m/s^2
    assert x.value > EDGE + 0.1  # the ball has left the edge
    fall = TABLE_HEIGHT + RADIUS - g * (x.value - EDGE) ** 2 / (2 * v.value ** 2)
    # the step's first-order lag, 1/2 g dt t, which the place's range holds (docs/tier_notes/tier8.md)
    lag = 0.5 * g * 0.001 * (x.value - EDGE) / v.value
    assert abs(y.value - fall) <= y.radius + lag + 1e-6
    assert abs(v.value - 1.84) <= v.radius + 1e-4  # the speed leaves the edge unchanged
    landing = EDGE + 1.84 * math.sqrt(2 * TABLE_HEIGHT / g)
    assert 1.29 < landing < 1.30
