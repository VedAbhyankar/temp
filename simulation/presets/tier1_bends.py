"""Tier 1's alternate universe of the projectile, built at Stop 1: the axes that talk (A1.5 bent).

A_WORLD_WHERE_THE_AXES_TALK couples the horizontal acceleration to the vertical velocity, a_x = -k v_y, and
launches the 45-degree ball of LAUNCH_45 in it. It is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut
over: language_spec.md 11.4). Derivation: docs/notes/tier_notes/tier1.md, entry 36.
"""

from simulation.presets.programs import from_programs

TIER1_BENDS_PRESETS = from_programs(
    1,
    (
        "A_WORLD_WHERE_THE_AXES_TALK",
    ),
)
