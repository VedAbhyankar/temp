"""Tier 7's trigger to leave: three boxes stacked on a floor.

Three 1 kg boxes, 0.4 m by 0.2 m, stand one on another on a floor on the Earth,
with e = 0, and should rest there for good. Tier 7 solves each step's contacts
afresh, one point after another for ten passes, with no memory of the step
before. Measured at 1 ms steps (THREE_BOX_STACK): in 200 steps the top box sinks
0.506 mm and tilts 1.21 mrad, every box turning from the first step, since the
first point of each pair is solved before the second; and each step's contact,
declared as a new impact found a step late, widens the ranges until at step 232
they can no longer place the boxes and the step refuses (A7.19).

This test asks Tier 7 for warm starting, the impulses of the step before kept and
applied first, as Tier 8's contact constraints do, and for the top box to rest
within a hundredth of a millimetre for a second. It fails with Tier 7's
vocabulary, a scene having no warm starting to turn on, and is marked as an
expected failure, strictly, for that reason alone: the lasting record of what
Tier 7 cannot do. Contact persistence, friction and joints are Tier 8's.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.scene import Scene


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 7 solves each step's contacts afresh: no warm starting, no persistent contact",
)
def test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(0.0 * DIMENSIONLESS)
    scene.add_static_body("Floor", Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    boxes = [
        scene.add_rigid_body(name, Vector2(0.0 * METRE, decimal(y, METRE)),
                             Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                             decimal("1", KILOGRAM),
                             shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
        for name, y in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5"))
    ]
    scene.set_warm_starting(True)  # Tier 8's: each contact's impulse carried to the next step
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()
    top = boxes[2].particle
    assert abs(top.x[1].value - 0.5) < 1e-5 and top.x[1].radius < 1e-5
