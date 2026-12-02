"""Tier 1's family members built at Stop 1 (docs/project/stops/stop01_specs.md, section 4).

Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4).
Derivations: docs/notes/tier_notes/tier1.md, entries of Stop 1.
"""

from simulation.presets.programs import from_programs

TIER1_FAMILY_PRESETS = from_programs(
    1,
    (
        "TWO_NORMS_AT_ONCE",
        "TAXICAB_CIRCLE",
        "HUYGENS_THEOREMS_ON_CIRCLES",
        "ACCELERATION_OFF_CENTRE",
        "CYCLOID_EVOLUTE",
        "HANDEDNESS_SWEEP",
    ),
)
