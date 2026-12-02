"""Tier 1's worlds, built at Stop 1: the alternate universes and sweeps its families lacked.

SPEEDS_THAT_DO_NOT_ADD bends A1.13 (velocities add) to a limiting speed, a preview of Tier 13a said as such. It is
built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4). Derivation:
docs/notes/tier_notes/tier1.md, entry 35.
"""

from simulation.presets.programs import from_programs

TIER1_WORLDS_PRESETS = from_programs(
    1,
    (
        "SPEEDS_THAT_DO_NOT_ADD",
    ),
)
