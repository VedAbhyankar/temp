"""Tier 6's trigger to leave: a spinning box dropped onto a spinning box.

Two 1 kg boxes, 0.2 m square, the upper one turning at 5 rad/s as it falls onto
the lower one, which turns the other way. Where the corner of one strikes the
face of the other decides what the blow does: a blow through the centre of mass
moves a box without turning it, and a blow at a corner both moves it and spins
it, by r x J for an impulse J at the offset r. Tier 6's bodies have shapes and
spins, but nothing finds where two shapes touch: Tier 4's collision acts along
the line of centres, between points, and no contact point exists to cross an
impulse with.

This test asks Tier 6 for the point where the boxes touch. It fails with Tier
6's vocabulary, a rigid body having no contact to read, and is marked as an
expected failure, strictly, for that reason alone: the lasting record of what
Tier 6 cannot do. Contact points and impulses at them are Tier 7's.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.body import RigidBody
from engine.tier6_rotation.units import RADIAN_PER_SECOND


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 6's bodies turn, but nothing finds where two shapes touch",
)
def test_a_spinning_box_dropped_on_a_spinning_box_is_struck_at_a_corner():
    side = decimal("0.2", METRE)
    upper = RigidBody(
        Vector2(0.0 * METRE, decimal("0.25", METRE)),
        Vector2(0.0 * METRE_PER_SECOND, decimal("-2", METRE_PER_SECOND)),
        decimal("1", KILOGRAM), shapes.Box(side, side), omega=decimal("5", RADIAN_PER_SECOND),
    )  # fmt: skip
    lower = RigidBody(
        Vector2(0.0 * METRE, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        decimal("1", KILOGRAM), shapes.Box(side, side), omega=decimal("-5", RADIAN_PER_SECOND),
    )  # fmt: skip
    assert upper.contact_with(lower) is not None  # no body knows where it touches another
