"""Tier 3's presets: scenes for every kind of question work, energy and power
answer about the motions Tier 2 makes. Energy is read from each run, and
nothing in a run uses it: every scene here is Tier 2's, bodies with masses moved by
named forces and the scene's field, and the readings work out its energies
and the work each force did afterwards. Each is built from its program,
worlds/tier3/KEY.scene (language_spec.md 11.4); the explainers still show the same scene
as calls of the Scene.
"""

from simulation.presets.programs import from_programs

TIER3_PRESETS = from_programs(
    3,
    (
        "DROP_ENERGY",
        "EULER_ENERGY_DRIFT",
        "BLOCK_WORK",
        "THROWN_UP_ENERGY",
        "LAUNCH_ENERGY",
        "SAME_SPEED_ANY_DIRECTION",
        "WORK_BY_WEIGHT",
        "SIDEWAYS_WORK",
        "CAR_POWER",
        "ROCKET_WORK",
        "BRAKING_WORK",
        "SAME_WORK_TWO_RATES",
        "PUSH_APART",
        "ZERO_OF_POTENTIAL",
        "HEAVY_AND_LIGHT_ENERGY",
        "KICKS_IN_SPACE",
        "DRONE_CLIMB",
    ),
)
