"""Tier 1's presets: scenes in two and three axes for every kind of question vector kinematics answers.

Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4), whose calls are
the Scene's public methods; the explainer's "Build it yourself" code makes the same calls in Python.
"""

from simulation.presets.programs import from_programs

TIER1_PRESETS = from_programs(
    1,
    (
        "LAUNCH_45",
        "PROJECTILE_IN_COMPONENTS",
        "SAME_UPWARD_SPEED",
        "COMPLEMENTARY_ANGLES",
        "ROLLED_OFF_A_TABLE",
        "SEMI_PARABOLA",
        "MONKEY_AND_HUNTER",
        "CLIFF_LAUNCH",
        "KICK_TO_THE_SIDE",
        "RIVER_CROSSING",
        "RAIN_AND_CAR",
        "SIDEWAYS_BURN",
        "GALILEOS_CHORDS",
        "SLANTED_ACCELERATION",
        "THROWN_AT_A_WALL",
        "PASSING_SHIPS",
        "CROSSING_STRAIGHT_OVER",
        "BALL_FROM_A_MOVING_CART",
        "CLIMB_IN_A_CROSSWIND",
    ),
)
