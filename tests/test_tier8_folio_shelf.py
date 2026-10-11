"""Tier 8, Galileo's folio 116v: a rolling ball leaves a shelf over the table's edge (open).

A ball of radius 1 cm rolls without slipping along a level shelf at 1.84 m/s, the speed a ball
dropped 0.3 m down a ramp reaches (1/2 v^2 = 5/7 g h), and runs over the table's edge onto the
floor 0.7 m below. The engine refuses at the edge: the ball's place has ranges wider than its
radius there, so the corner test of the narrow phase (A7.3) cannot tell whether the centre lies
on the corner, and the spin's range jumps from 0.3 to 190 rad/s at the same moment
(docs/tier_notes/tier8.md, "Galileo's folio 116v"). The test is a strict expected failure until
the edge transition is decided.
"""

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


@pytest.mark.xfail(
    strict=True,
    raises=Exception,
    reason="open: the rolling ball's place ranges exceed its radius at the table's edge, and "
    "the corner test (A7.3) refuses (docs/tier_notes/tier8.md, Galileo's folio 116v)",
)
def test_a_ball_rolling_off_a_table_edge_lands_on_the_floor():
    scene, ball = _shelf(1.84)
    watch = scene.watch_position(ball.id, Quantity(RADIUS, METRE), axis=1)
    scene.stop_when(watch)
    scene.stop_at_time(decimal("3", SECOND))
    scene.run()
    assert scene.occurrences(watch), "the ball never reached the floor"
