"""Tier 8's second trigger: a steel block on a steel slope at 30 degrees.

A 1 kg block, 0.2 m by 0.1 m, is set at rest on a slope tilted 30 degrees on the
Earth. The handbook's coefficients for mild steel on mild steel, 0.74 at rest and
0.57 sliding (Tier 8's register, D8.8), hold it: it needs m g sin 30 = 4.91011 N
along the slope, and static friction can give up to 0.74 m g cos 30 = 6.29338 N.

Tier 7's contact can only push along its normal (A7.5). Measured in
BLOCK_ON_A_FRICTIONLESS_SLOPE at 1 ms steps: the slope's two points carry
0.00425228 N s each, the push across the slope, and nothing along it; at 0.2 s the
block moves down the slope at 0.982022 m/s, 4.91011 m/s^2 read from the run,
g sin 30 to the last digit; and its ranges, each step's contact declared as a new
impact found a step late, grow until the step refuses at 0.337 s (A7.19).

This test asks for surfaces and their friction, Tier 8's vocabulary, and for the
block to stay within a hundredth of a millimetre of where it was put for a second.
It fails with Tier 7's, a scene having no surfaces to give its bodies, and is marked
as an expected failure, strictly, for that reason alone.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.scene import Scene


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 7's contact pushes along its normal alone: no surfaces, no friction",
)
def test_a_steel_block_on_a_steel_slope_at_30_degrees_stays_put():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal("30", DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))
    slope = scene.add_static_body("Slope", Vector2(0.0 * METRE, 0.0 * METRE),
                                  shapes.Box(decimal("4", METRE), decimal("1", METRE)),
                                  orientation=tilt)  # fmt: skip
    block = scene.add_rigid_body("Block", decimal("0.55", METRE) * across,
                                 Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                                 decimal("1", KILOGRAM),
                                 shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
                                 orientation=tilt)  # fmt: skip
    start = block.particle.x
    scene.set_surface(slope.id, "mild steel")  # Tier 8's: a body's surface, for its friction
    scene.set_surface(block.id, "mild steel")
    scene.set_friction("mild steel", "mild steel",
                       decimal("0.74", DIMENSIONLESS), decimal("0.57", DIMENSIONLESS))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()
    moved = (block.particle.x - start).magnitude()
    assert moved.value < 1e-5 and moved.upper < 1e-5
