"""Tier 0's presets: a scene for every kind of question scalar kinematics answers.

Each is built from its program, worlds/tier0/KEY.scene (Tier 0 is cut over: language_spec.md 11.4), whose calls are
the Scene's public methods; the explainer's "Build it yourself" code makes the same calls in Python.
"""

from simulation.presets.programs import from_programs

TIER0_PRESETS = from_programs(
    0,
    (
        "BALL_DROP",
        "CAR_FROM_REST",
        "HALVING_THE_STEP",
        "EULER_ERROR_GROWS",
        "TIMES_SQUARED",
        "ODD_NUMBERS",
        "THROWN_UP",
        "LEDGE_THROW",
        "BRAKING_CAR",
        "CRUISING",
        "CHASE",
        "HEAD_ON",
        "DROPPED_AND_THROWN",
        "ROCKET",
        "TRIP",
        "ADDED_ACCELERATION",
    ),
)
