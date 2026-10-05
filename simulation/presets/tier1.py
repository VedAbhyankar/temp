"""Tier 1's presets: scenes in two and three axes for every kind of question
vector kinematics answers. Each build function calls the Scene's public
methods and nothing else, written out in full so its explainer can show the
very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.angles import degrees, polar, spherical
from engine.tier1_vectors.vector import Vector2, Vector3


def launch_45(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def same_upward_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for name, along in (("Slow ball", "5"), ("Fast ball", "25")):
        ball = scene.add_object(
            name,
            x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=Vector2(decimal(along, METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def complementary_angles(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for angle in ("15", "30", "45", "60", "75"):
        ball = scene.add_object(
            f"{angle} degrees",
            x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def rolled_off_a_table(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for name, along in (("Rolled ball", "3"), ("Dropped ball", "0")):
        ball = scene.add_object(
            name,
            x=Vector2(0.0 * METRE, decimal("1.225", METRE)),
            v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def semi_parabola(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("44.1", METRE)),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def monkey_and_hunter(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    dart = scene.add_object(
        "Dart",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("20", METRE_PER_SECOND), decimal("10", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    monkey = scene.add_object(
        "Monkey",
        x=Vector2(decimal("20", METRE), decimal("10", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    scene.stop_when(scene.watch_meeting(dart.id, monkey.id, axis=0))


def cliff_launch(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("30", METRE)),
        v=polar(decimal("15", METRE_PER_SECOND), degrees(decimal("30", DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def kick_to_the_side(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    for name, turn in (("Straight kick", "0"), ("Kick turned 30 degrees", "30")):
        ball = scene.add_object(
            name,
            x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
            v=spherical(
                decimal("20", METRE_PER_SECOND),
                degrees(decimal("45", DIMENSIONLESS)),
                degrees(decimal(turn, DIMENSIONLESS)),
            ),
            a=Vector3(
                0.0 * METRE_PER_SECOND_SQUARED,
                decimal("-9.8", METRE_PER_SECOND_SQUARED),
                0.0 * METRE_PER_SECOND_SQUARED,
            ),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def river_crossing(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_object(
        "Float",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    boat = scene.add_object(
        "Boat",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))


def rain_and_car(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_object(
        "Car",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    drop = scene.add_object(
        "Raindrop",
        x=Vector2(decimal("37.5", METRE), decimal("50", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_position(drop.id, 0.0 * METRE, axis=1))


def sideways_burn(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    probe = scene.add_object(
        "Probe",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.schedule_acceleration(
        probe.id,
        decimal("2", SECOND),
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("2", METRE_PER_SECOND_SQUARED)),
    )
    scene.schedule_acceleration(
        probe.id,
        decimal("7", SECOND),
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
    scene.stop_at_time(decimal("12", SECOND))
