"""Tier 3's thought experiments: work seen from two frames, speed counted twice, and a law
that changes with time.

A ball is thrown up while the Earth's pull is off, and the pull comes on when the ball
is 10 m up: it passes its starting height on the way down at 17.2 m/s, faster than it
was thrown, because energy is kept only by a law that stays the same in time. One push
throws a ball on the platform and one on a moving train: it does 100 J on the first and
700 J on the second, each ball gains exactly the work done on it, and the train, pushed
back by the thrower's feet, gives up the 600 J between them. Two cars dropped from the
heights that give them 100 and 200 km/h at the ground show that twice the speed takes
four times the height. Each build function calls the Scene's public methods and
nothing else, written out in full so its explainer can show the very same code.

Derivations: docs/tier_notes/tier3.md, sections 1 to 3.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation.presets.preset import Preset


def pull_switched_on_mid_flight(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_field_on("planet", False)
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("10", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.schedule_field("planet", decimal("1", SECOND), True)
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def work_seen_from_a_train(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    push = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
    on_the_platform = scene.add_body(
        "Ball thrown on the platform",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    on_the_train = scene.add_body(
        "Ball thrown on the train",
        x=Vector2(0.0 * METRE, decimal("3", METRE)),
        v=Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    train = scene.add_body(
        "Train",
        x=Vector2(0.0 * METRE, decimal("6", METRE)),
        v=Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("40000", KILOGRAM),
    )
    scene.set_force(on_the_platform.id, "hand", push)
    scene.schedule_force(on_the_platform.id, decimal("0.2", SECOND), "hand", None)
    scene.set_force_pair(on_the_train.id, train.id, "hand", push)
    scene.schedule_force_pair(on_the_train.id, train.id, decimal("0.2", SECOND), "hand", None)
    scene.stop_at_time(decimal("1", SECOND))


def crash_as_a_fall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_planet("earth")
    for name, along, height, speed in (
        ("Car at 100 km/h", "0", "39.29", "-27.7778"),
        ("Car at 200 km/h", "8", "157.15", "-55.5556"),
    ):
        car = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1500", KILOGRAM),
        )
        scene.watch_velocity(car.id, decimal(speed, METRE_PER_SECOND), axis=1)
        ground = scene.watch_position(car.id, 0.0 * METRE, axis=1)
    scene.stop_when(ground)


TIER3_THOUGHT_PRESETS = [
    Preset(
        "PULL_SWITCHED_ON_MID_FLIGHT",
        "The pull switched on mid-flight",
        "A 1 kg ball thrown up at 10 m/s with the Earth's pull switched off; the pull comes on "
        "1 s later, 10 m up, and the ball comes back down past its start at 17.2 m/s: 98.2 J "
        "more than it left with, made where the law changed with time.",
        pull_switched_on_mid_flight,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "WORK_SEEN_FROM_A_TRAIN",
        "Work seen from a train",
        "One 100 N push for 0.2 s on a 2 kg ball at rest and on one riding a train at 30 m/s: "
        "it does 100 J on the first and 700 J on the second, each gains exactly that, and the "
        "train the thrower stands on gives up the 600 J between them.",
        work_seen_from_a_train,
        focus="Ball thrown on the train",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=3,
    ),
    Preset(
        "CRASH_AS_A_FALL",
        "A crash as a fall",
        "A 1500 kg car dropped 39.29 m in the Earth's real pull hits the ground at 100 km/h; "
        "to hit it at 200 km/h it must fall 157.15 m, four times as far.",
        crash_as_a_fall,
        focus="Car at 100 km/h",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=3,
    ),
]
