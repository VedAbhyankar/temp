"""Tier 0's presets built at Stop 1 from the specs of docs/project/stops/stop01_specs.md, section 3.

Each is built from its program, worlds/tier0/KEY.scene (Tier 0 is cut over: language_spec.md 11.4). The ranges are
written in the programs as the spec writes them: a range of `3.0 m/s +- 0.05 m/s` is [2.95, 3.05] m/s, a labelled
least count where the spec labels it. Derivations and the runs' readings: docs/notes/tier_notes/tier0.md.
"""

from simulation.presets.programs import from_programs

TIER0_STOP01_PRESETS = from_programs(
    0,
    (
        "CRUISING_SWEEP",
        "TWO_CARS_THAT_MAY_HAVE_MET",
        "MEETING_OF_RANGES",
        "CHASE_AT_EQUAL_SPEEDS",
        "RANGE_IN_MOTION",
        "GALILEOS_TRUNCATED_ROOTS",
        "RANGE_BY_ITS_INPUT",
        "GALILEOS_SHIP_CABIN",
        "DECK_SPEED_SWEEP",
        "SHIP_THAT_FLUTTERS",
        "ZENO_SPEED_RATIOS",
        "TORTOISE_SPEEDS_UP",
        "TIMED_FINISH",
    ),
)
