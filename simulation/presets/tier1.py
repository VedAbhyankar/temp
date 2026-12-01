"""Tier 1's presets: scenes in two and three axes for every kind of question
vector kinematics answers. Each build function calls the Scene's public
methods and nothing else, written out in full so its explainer can show the
very same code.
"""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.angles import cos, degrees, polar, spherical
from mathematics.vector import Y_HAT2, Vector, Vector2, Vector3
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error


def launch_45(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("10.19", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("40.74", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector.zero(2, METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        a=pull * Y_HAT2,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def projectile_in_components(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("20.37", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("61.11", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("15", METRE_PER_SECOND), decimal("20", METRE_PER_SECOND)),
        a=pull * Y_HAT2,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def same_upward_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("11.01", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("74.9", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    for name, along in (("Slow ball", "5"), ("Fast ball", "25")):
        ball = scene.add_object(
            name,
            x=Vector.zero(2, METRE),
            v=Vector2(decimal(along, METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
            a=pull * Y_HAT2,
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def complementary_angles(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("19.1", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("40.74", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    for angle in ("15", "30", "45", "60", "75"):
        ball = scene.add_object(
            f"{angle} degrees",
            x=Vector.zero(2, METRE),
            v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
            a=pull * Y_HAT2,
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def rolled_off_a_table(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("1.225", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("1.50", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    for name, along in (("Rolled ball", "3"), ("Dropped ball", "0")):
        ball = scene.add_object(
            name,
            x=Vector2(0.0 * METRE, decimal("1.225", METRE)),
            v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            a=pull * Y_HAT2,
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def semi_parabola(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("44.1", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("30.0", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("44.1", METRE)),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=pull * Y_HAT2,
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def monkey_and_hunter(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("15.1", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("20.0", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    dart = scene.add_object(
        "Dart",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("20", METRE_PER_SECOND), decimal("10", METRE_PER_SECOND)),
        a=pull * Y_HAT2,
    )
    monkey = scene.add_object(
        "Monkey",
        x=Vector2(decimal("20", METRE), decimal("10", METRE)),
        v=Vector.zero(2, METRE_PER_SECOND),
        a=pull * Y_HAT2,
    )
    scene.stop_when(scene.watch_meeting(dart.id, monkey.id, axis=0))


def cliff_launch(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("32.9", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("43.6", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("30", METRE)),
        v=polar(decimal("15", METRE_PER_SECOND), degrees(decimal("30", DIMENSIONLESS))),
        a=pull * Y_HAT2,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def kick_to_the_side(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("10.19", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("40.74", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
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
                pull,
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
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    boat = scene.add_object(
        "Boat",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))


def rain_and_car(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_object(
        "Car",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    drop = scene.add_object(
        "Raindrop",
        x=Vector2(decimal("37.5", METRE), decimal("50", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_position(drop.id, 0.0 * METRE, axis=1))


def sideways_burn(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    probe = scene.add_object(
        "Probe",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.schedule_acceleration(
        probe.id,
        decimal("2", SECOND),
        decimal("2", METRE_PER_SECOND_SQUARED) * Y_HAT2,
        until=decimal("7", SECOND),
    )
    scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
    scene.stop_at_time(decimal("12", SECOND))


def galileos_chords(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("19.6", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("8.5", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    g = -pull
    for name, a, end in (
        (
            "Down the diameter",
            pull * Y_HAT2,
            "0",
        ),
        (
            "Chord 30 degrees from the vertical",
            polar(
                g * cos(degrees(decimal("30", DIMENSIONLESS))),
                degrees(decimal("-60", DIMENSIONLESS)),
            ),
            "4.9",
        ),
        (
            "Chord 60 degrees from the vertical",
            polar(
                g * cos(degrees(decimal("60", DIMENSIONLESS))),
                degrees(decimal("-30", DIMENSIONLESS)),
            ),
            "14.7",
        ),
    ):
        ball = scene.add_object(
            name,
            x=Vector2(0.0 * METRE, decimal("19.6", METRE)),
            v=Vector.zero(2, METRE_PER_SECOND),
            a=a,
        )
        end_of_chord = scene.watch_position(ball.id, decimal(end, METRE), axis=1)
    scene.stop_when(end_of_chord)


def slanted_acceleration(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("11.0", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("7.54", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
        a=Vector2(
            decimal("-5", METRE_PER_SECOND_SQUARED), pull
        ),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=0)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def thrown_at_a_wall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("11.0", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("10.0", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("5", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
        a=pull * Y_HAT2,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, decimal("10", METRE), axis=0))


def passing_ships(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    ship_a = scene.add_object(
        "Ship A",
        x=Vector.zero(2, METRE),
        v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    ship_b = scene.add_object(
        "Ship B",
        x=Vector2(decimal("120", METRE), decimal("30", METRE)),
        v=Vector2(decimal("-6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.watch_meeting(ship_a.id, ship_b.id, axis=0)
    scene.stop_at_time(decimal("20", SECOND))


def crossing_straight_over(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    current = Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    through_the_water = Vector2(decimal("-3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND))
    scene.add_object(
        "Float",
        x=Vector.zero(2, METRE),
        v=current,
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    boat = scene.add_object(
        "Boat",
        x=Vector.zero(2, METRE),
        v=through_the_water + current,
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))


def ball_from_a_moving_cart(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("4.9", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("4.0", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    cart_velocity = Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    throw = Vector2(0.0 * METRE_PER_SECOND, decimal("9.8", METRE_PER_SECOND))
    scene.add_object(
        "Cart",
        x=Vector.zero(2, METRE),
        v=cart_velocity,
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )
    ball = scene.add_object(
        "Ball",
        x=Vector.zero(2, METRE),
        v=throw + cart_velocity,
        a=pull * Y_HAT2,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def climb_in_a_crosswind(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.1", SECOND))
    wind = Vector3(decimal("9", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    through_the_air = Vector3(
        0.0 * METRE_PER_SECOND, decimal("3", METRE_PER_SECOND), decimal("40", METRE_PER_SECOND)
    )
    no_acceleration = Vector3(
        0.0 * METRE_PER_SECOND_SQUARED,
        0.0 * METRE_PER_SECOND_SQUARED,
        0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.add_object(
        "Balloon",
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=wind,
        a=no_acceleration,
    )
    plane = scene.add_object(
        "Plane",
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=through_the_air + wind,
        a=no_acceleration,
    )
    scene.watch_position(plane.id, decimal("2000", METRE), axis=2)
    scene.stop_when(scene.watch_position(plane.id, decimal("300", METRE), axis=1))


TIER1_PRESETS = [
    Preset(
        "LAUNCH_45",
        "Ball launched at 45 degrees",
        "20 m/s at 45 degrees: 10.204 m up at 1.443 s, and down 40.816 m away at 2.886 s.",
        launch_45,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        compare=(decimal("0.01", SECOND), decimal("0.001", SECOND)),
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "PROJECTILE_IN_COMPONENTS",
        "A projectile, vector and components",
        "Thrown at (15, 20) m/s: velocity and acceleration as arrows, the displacement from the "
        "throw, and x(t) and y(t) beside the path; up at 20.408 m, down 61.224 m away at 4.082 s.",
        projectile_in_components,
        focus="Ball",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=1,
        shows=("displacement", "velocity", "acceleration", "components", "time graphs"),
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "SAME_UPWARD_SPEED",
        "One upward speed, two speeds along",
        "Both thrown up at 14.7 m/s, one along at 5 m/s and one at 25 m/s: both land at 3 s, "
        "15 m and 75 m out.",
        same_upward_speed,
        focus="Fast ball",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "COMPLEMENTARY_ANGLES",
        "Angles that land together",
        "At 20 m/s, 15 and 75 degrees land 20.408 m out, 30 and 60 degrees 35.348 m, and 45 "
        "degrees farthest, 40.816 m.",
        complementary_angles,
        focus="45 degrees",
        view="plane",
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "ROLLED_OFF_A_TABLE",
        "Rolled off a table, and dropped",
        "From 1.225 m, one ball rolled off at 3 m/s and one let go beside it: both land at "
        "0.5 s.",
        rolled_off_a_table,
        focus="Rolled ball",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "SEMI_PARABOLA",
        "Galileo's semi-parabola",
        "Level at 10 m/s from 44.1 m: 10, 20, 30 m along as it falls 4.9, 19.6, 44.1 m; down "
        "at 3 s.",
        semi_parabola,
        focus="Ball",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=1,
        no_evidence="Galileo's semi-parabola, a consequence of the vacuum law under a constant pull: the scenario's own numbers, and no measured fall is modelled",
    ),
    Preset(
        "MONKEY_AND_HUNTER",
        "The monkey and the hunter",
        "A dart aimed straight at a monkey that lets go at the shot: they meet at 1 s, 5.1 m "
        "up.",
        monkey_and_hunter,
        focus="Dart",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=1,
        no_evidence="a thought experiment: the argument is the scenario's, and no measured motion is modelled",
    ),
    Preset(
        "CLIFF_LAUNCH",
        "Thrown from a cliff",
        "15 m/s at 30 degrees from 30 m up: 32.870 m high at 0.765 s, down 43.587 m out at "
        "3.355 s.",
        cliff_launch,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "KICK_TO_THE_SIDE",
        "A kick turned to the side",
        "Two kicks at 20 m/s and 45 degrees up, one turned 30 degrees round: both land "
        "40.816 m away at 2.886 s.",
        kick_to_the_side,
        focus="Kick turned 30 degrees",
        view="solid",
        strobe=decimal("0.25", SECOND),
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "RIVER_CROSSING",
        "Crossing a river",
        "Across at 4 m/s in a 3 m/s current: 5 m/s over the ground, 100 m across in 25 s, "
        "75 m downstream.",
        river_crossing,
        focus="Boat",
        view="plane",
        strobe=decimal("5", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "RAIN_AND_CAR",
        "Rain seen from a moving car",
        "Rain falling at 8 m/s comes at 10 m/s, slanting, to a car doing 6 m/s.",
        rain_and_car,
        focus="Raindrop",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "SIDEWAYS_BURN",
        "A sideways burn",
        "Gliding at 10 m/s, 2 m/s^2 sideways from 2 s to 7 s: 5 m/s sideways at 4.5 s, and "
        "at (120, 75) m at 12 s.",
        sideways_burn,
        focus="Probe",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "GALILEOS_CHORDS",
        "Galileo's chords",
        "From the top of a circle 19.6 m tall, down the diameter and down chords 30 and 60 "
        "degrees from the vertical: all reach the circle at 2 s.",
        galileos_chords,
        focus="Chord 30 degrees from the vertical",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=1,
        no_evidence="Galileo's theorem of chords, argued from geometry on a frictionless slide: no measured slide is modelled",
    ),
    Preset(
        "SLANTED_ACCELERATION",
        "Acceleration at a slant",
        "Thrown at (10, 14.7) m/s with a = (-5, -9.8) m/s^2: top at 1.5 s, farthest along, "
        "10 m, at 2 s, and back down 7.5 m out at 3 s.",
        slanted_acceleration,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "THROWN_AT_A_WALL",
        "Thrown at a wall",
        "Thrown at (5, 14.7) m/s at a wall 10 m away: it reaches the wall at 2 s, 9.8 m up, "
        "already falling.",
        thrown_at_a_wall,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        no_evidence="an idealized projectile with the scenario's own numbers: no drag, and no measured flight is modelled",
    ),
    Preset(
        "PASSING_SHIPS",
        "Ships passing",
        "Two ships at 6 m/s on opposite courses 30 m apart: level along x at 10 s, 60 m out, "
        "and still 30 m apart.",
        passing_ships,
        focus="Ship B",
        view="plane",
        strobe=decimal("2", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "CROSSING_STRAIGHT_OVER",
        "Crossing straight over",
        "Heading upstream at (-3, 4) m/s through a 3 m/s current: straight across 100 m in "
        "25 s, at 5 m/s as seen from a float.",
        crossing_straight_over,
        focus="Boat",
        view="plane",
        strobe=decimal("5", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "BALL_FROM_A_MOVING_CART",
        "Thrown up from a moving cart",
        "Thrown straight up at 9.8 m/s from a cart doing 2 m/s: top at 1 s, and back in the "
        "cart at 2 s, 4 m along.",
        ball_from_a_moving_cart,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
    Preset(
        "CLIMB_IN_A_CROSSWIND",
        "Climbing in a crosswind",
        "Climbing at (0, 3, 40) m/s through air drifting at 9 m/s across: 41.110 m/s over the "
        "ground, and 300 m up at 100 s, 900 m downwind.",
        climb_in_a_crosswind,
        focus="Plane",
        view="solid",
        strobe=decimal("10", SECOND),
        tier=1,
        no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled",
    ),
]
