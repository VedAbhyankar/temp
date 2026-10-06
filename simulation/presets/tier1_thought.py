"""Tier 1's thought experiments: Galileo's ship, put on rails.

A game of catch is played on a train at 30 m/s and on the platform, and the two
games are one game; a cannon on a train fires one ball backwards at the train's
speed, which drops straight down for the platform, and one forwards, which flies
twice as far; one ball is thrown up beside two trains, one steady and one
speeding up, and only the speeding one leaves it behind. Each body is a body
without a mass: its acceleration is given, the Earth's pull at the ground, about
9.82 m/s^2 down (Tier 5 derives the 9.82022 m/s^2, A5.27). Each build function
calls the Scene's public methods and nothing else, written out in full so its
explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from simulation.presets.preset import Preset


def catch_on_a_train(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    train = Vector2(decimal("30", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    throw = Vector2(decimal("4", METRE_PER_SECOND), decimal("4.91", METRE_PER_SECOND))
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    fall = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED))
    none = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
    hand = Vector2(0.0 * METRE, 0.0 * METRE)
    four_metres_on = Vector2(decimal("4", METRE), 0.0 * METRE)
    scene.add_object("Thrower on the platform", x=hand, v=still, a=none)
    platform_catcher = scene.add_object(
        "Catcher on the platform", x=four_metres_on, v=still, a=none
    )
    platform_ball = scene.add_object("Ball on the platform", x=hand, v=throw, a=fall)
    scene.add_object("Thrower on the train", x=hand, v=train, a=none)
    train_catcher = scene.add_object("Catcher on the train", x=four_metres_on, v=train, a=none)
    train_ball = scene.add_object("Ball on the train", x=hand, v=train + throw, a=fall)
    scene.watch_meeting(platform_ball.id, platform_catcher.id, axis=0)
    scene.watch_meeting(train_ball.id, train_catcher.id, axis=0)
    scene.stop_at_time(decimal("1.2", SECOND))


def fired_backwards_from_a_train(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    train = Vector2(decimal("25", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    backwards = Vector2(decimal("-25", METRE_PER_SECOND), decimal("9.82", METRE_PER_SECOND))
    forwards = Vector2(decimal("25", METRE_PER_SECOND), decimal("9.82", METRE_PER_SECOND))
    fall = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED))
    none = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
    muzzle = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.add_object("Cannon on the train", x=muzzle, v=train, a=none)
    back = scene.add_object("Ball fired backwards", x=muzzle, v=train + backwards, a=fall)
    ahead = scene.add_object("Ball fired forwards", x=muzzle, v=train + forwards, a=fall)
    scene.watch_position(back.id, 0.0 * METRE, axis=1)
    scene.watch_position(ahead.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("2.2", SECOND))


def one_ball_two_trains(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    trains = Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    up = Vector2(0.0 * METRE_PER_SECOND, decimal("4.91", METRE_PER_SECOND))
    hand = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.add_object(
        "Thrower on the steady train",
        x=hand,
        v=trains,
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.add_object(
        "Thrower on the speeding train",
        x=hand,
        v=trains,
        a=Vector2(decimal("2", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED),
    )
    ball = scene.add_object(
        "Ball",
        x=hand,
        v=trains + up,
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED)),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


TIER1_THOUGHT_PRESETS = [
    Preset(
        "CATCH_ON_A_TRAIN",
        "Catch on a train and on the platform",
        "The same lob, 4 m forward and 4.91 m/s up, thrown on a train at 30 m/s and on the "
        "platform: both balls reach their catchers at 1 s, the train's 34 m along the track.",
        catch_on_a_train,
        focus="Ball on the train",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=1,
    ),
    Preset(
        "FIRED_BACKWARDS_FROM_A_TRAIN",
        "Fired backwards from a train",
        "A cannon on a train at 25 m/s fires one ball backwards at 25 m/s, which goes straight "
        "up and down for the platform, and one forwards, which lands 100 m on: velocities add.",
        fired_backwards_from_a_train,
        focus="Ball fired backwards",
        view="plane",
        strobe=decimal("0.2", SECOND),
        tier=1,
    ),
    Preset(
        "ONE_BALL_TWO_TRAINS",
        "One ball, two trains",
        "A ball thrown straight up beside two trains at 10 m/s lands back in the steady "
        "train's hand at 1 s, and 1 m behind the train speeding up at 2 m/s^2.",
        one_ball_two_trains,
        focus="Ball",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=1,
    ),
]
