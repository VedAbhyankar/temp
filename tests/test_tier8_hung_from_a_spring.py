"""Tier 8's trigger to leave: a block hung where a spring would hang it.

A 1 kg block hangs in the Earth's pull from a ceiling by a distance joint whose length
is the length a 100 N/m spring would hang it at: the spring's rest length, 0.5 m, plus
its static stretch, m g / k = 0.0982022 m with g = 9.82022 m/s^2. Pulled down 5 cm and
released, a spring would carry the block through x(t) = -0.05 cos(10 t) m about that
place, with the period 2 pi sqrt(m / k) = 0.62832 s: in half a period, 0.32 s, its height
changes by 10 cm. A joint is rigid. Its projection puts the block back on the joint's
circle at the first step (Tier 8's plan, A8.7), and its height then changes by the
joint's violation alone. Soft constraints are forbidden at Tier 8 (the spec, Tier 8,
"Explicitly forbidden"), so no Tier 8 call can make the block bounce.

The test asks for a height that changes by more than 4 cm within 0.32 s. It is written in
Tier 8's vocabulary (`add_distance_joint`, its anchor a place in the scene, on a rigid
body, since a joint turns what it holds); until Tier 8 is on main the scene has no such
call and the test fails for that reason (AttributeError), and once Tier 8 lands it fails
on its assertion. Either way it is a strict expected failure: the
lasting record of what Tier 8 cannot do. Tier 9's spring passes the same scene
(tests/test_tier9_spring.py).
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.scene import Scene

CEILING = "2"  # m above the ground below the origin
HANGING = "0.5982022"  # m: the rest length 0.5 m plus the static stretch m g / k
PULLED = "0.05"  # m below the place the spring would hold it


@pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, AssertionError),
    reason="Tier 8's joint is rigid, and soft constraints are forbidden at Tier 8",
)
def test_a_block_pulled_down_and_released_bounces_with_a_period_of_0_628_s():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    at = decimal(CEILING, METRE) - decimal(HANGING, METRE) - decimal(PULLED, METRE)
    block = scene.add_rigid_body(
        "Block",
        Vector2(0.0 * METRE, at),
        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        decimal("1", KILOGRAM),
        shapes.Box(decimal("0.1", METRE), decimal("0.1", METRE)),
    )
    scene.set_position_correction("projection")  # A8.7: the block put back on the joint
    scene.add_distance_joint(
        "Hanger",
        block.id,
        block.particle.x,
        anchor_second=Vector2(0.0 * METRE, decimal(CEILING, METRE)),
        length=decimal(HANGING, METRE),
    )
    heights = []
    while scene.time.value < 0.32:
        scene.step()
        heights.append(block.particle.x[1].value)
    assert max(heights) - min(heights) > 0.04
