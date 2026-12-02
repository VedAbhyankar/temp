"""Tier 0's alternate universes, built at Stop 1: the assumptions of Tier 0 a scene may bend.

Each preset bends one assumption by a Scene switch on its id: A0.2 (a lattice of cells), A0.17 (time run
backwards) and A0.44 (a register of set binary places). Each is built from its program, worlds/tier0/KEY.scene
(Tier 0 is cut over: language_spec.md 11.4). Derivation: docs/notes/tier_notes/tier0.md, "Methods and proofs",
`tier0_bends.py`.
"""

from simulation.presets.programs import from_programs

TIER0_BENDS_PRESETS = from_programs(
    0,
    (
        "CRUISING_ON_A_LATTICE",
        "ZENO_ON_A_LATTICE",
        "TIME_RUN_BACKWARDS",
        "CLOCK_THAT_ROUNDS",
        "CLOCK_WITHOUT_A_LEAST_COUNT",
        "RANGES_THAT_MISS",
    ),
)
