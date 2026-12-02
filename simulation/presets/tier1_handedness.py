"""Tier 1's handedness presets (A1.27): a wheel's turning down its axle, a right-handed helix beside its mirror image,
the same wheel in a left-handed world, and a flat motion whose r x v is a scalar and, drawn out of the plane, a vector.

Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4).
"""

from simulation.presets.programs import from_programs

TIER1_HANDEDNESS_PRESETS = from_programs(
    1,
    (
        "RIGHT_HAND_WHEEL",
        "MIRROR_HELIX",
        "LEFT_HANDED_WORLD",
        "FLAT_CROSS_PRODUCT",
    ),
)
