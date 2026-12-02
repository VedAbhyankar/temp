"""Tier 3's thought experiments: work seen from two frames, speed counted twice, and a law
that changes with time.

A ball is thrown up while the Earth's pull is off, and the pull comes on when the ball
is 10 m up: it passes its starting height on the way down at 17.2 m/s, faster than it
was thrown, because energy is kept only by a law that stays the same in time. One push
throws a ball on the platform and one on a moving train: it does 100 J on the first and
700 J on the second, each ball gains exactly the work done on it, and the train, pushed
back by the thrower's feet, gives up the 600 J between them. Two cars dropped from the
heights that give them 100 and 200 km/h at the ground show that twice the speed takes
four times the height. Each is built from its program, worlds/tier3/KEY.scene (language_spec.md 11.4).

Derivations: docs/notes/tier_notes/tier3.md, sections 1 to 3.
"""

from simulation.presets.programs import from_programs

TIER3_THOUGHT_PRESETS = from_programs(
    3,
    (
        "PULL_SWITCHED_ON_MID_FLIGHT",
        "WORK_SEEN_FROM_A_TRAIN",
        "CRASH_AS_A_FALL",
    ),
)
