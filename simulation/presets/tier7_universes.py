"""Tier 7's alternate universes from the collisions catalogue, each through scene.bend.

A universe where a contact's two pushes act on parallel lines apart (A7.5 bent): equal and
opposite, so momentum is kept, and a couple, so angular momentum is not. Each build calls the
Scene's public methods alone, so its explainer can show the same code. The contract:
docs/UNIVERSES.md; the derivation: docs/tier_notes/tier7.md, "Pushes on two lines".
"""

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
from simulation.presets.preset import Preset


def pushes_on_two_lines(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.bend("A7.5", decimal("0.05", METRE))  # each push's line 5 cm off, to its own side
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    for name, x, speed in (("Striker", "-0.3", "1"), ("Target", "0", "0")):
        scene.add_rigid_body(
            name,
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.1", METRE)),
        )
    scene.stop_at_time(decimal("0.3", SECOND))


TIER7_UNIVERSE_PRESETS = [
    Preset(
        "PUSHES_ON_TWO_LINES",
        "Pushes on two lines",
        "Two 1 kg discs meet head on at 1 m/s in a universe where a contact's two pushes act on "
        "parallel lines 10 cm apart. The pushes are equal and opposite, so the momentum stays "
        "1 kg m/s and, at e = 1, the energy 0.5 J; yet both discs leave spinning clockwise at "
        "6.67 rad/s, and the pair's angular momentum, zero before, is -0.0667 kg m²/s after.",
        pushes_on_two_lines,
        focus="Target",
        view="plane",
        tier=7,
    ),
]
