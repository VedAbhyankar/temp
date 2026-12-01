"""Tier 0's presets: a scene for every kind of question scalar kinematics
answers. Each build function calls the Scene's public methods and nothing
else, written out in full so its explainer can show the very same code.
"""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM
from simulation.datasets.galileo import GALILEO
from simulation.datasets.timed_falls import TIMED_FALLS, riccioli_drag_shift
from simulation.data import ModelError
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, uniform_field_model_error


def ball_drop(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")  # the planet's real pull, no uniform field (item 72)
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.carry_model_error(
        "the uniform field over the drop",
        uniform_field_model_error(decimal("20", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def car_from_rest(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_object(
        "Car",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=decimal("2", METRE_PER_SECOND_SQUARED),
    )
    scene.stop_at_time(decimal("10", SECOND))


def halving_the_step(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.1", SECOND))
    ball = scene.add_object(
        "Ball",
        x=decimal("20", METRE),
        v=0.0 * METRE_PER_SECOND,
        a=fall,
    )
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("20", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))


def euler_error_grows(scene):
    scene.set_step_size(decimal("0.1", SECOND))
    car = scene.add_object(
        "Car",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=decimal("2", METRE_PER_SECOND_SQUARED),
    )
    scene.watch_position(car.id, decimal("25", METRE))
    scene.stop_at_time(decimal("10", SECOND))


def times_squared(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.001", SECOND))
    for height in ("4.9", "19.6", "44.1"):
        ball = scene.add_object(
            f"Ball from {height} m",
            x=decimal(height, METRE),
            v=0.0 * METRE_PER_SECOND,
            a=fall,
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE)
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("44.1", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(landing)


def odd_numbers(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_object(
        "Ball",
        x=decimal("80", METRE),
        v=0.0 * METRE_PER_SECOND,
        a=fall,
    )
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("80", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_at_time(decimal("4", SECOND))


def thrown_up(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=0.0 * METRE,
        v=decimal("14.7", METRE_PER_SECOND),
        a=fall,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("11.00", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))


def ledge_throw(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.0001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=decimal("9.8", METRE),
        v=decimal("4.9", METRE_PER_SECOND),
        a=fall,
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("11.02", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))


def braking_car(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    car = scene.add_object(
        "Car",
        x=0.0 * METRE,
        v=decimal("30", METRE_PER_SECOND),
        a=decimal("-6", METRE_PER_SECOND_SQUARED),
    )
    scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND))


def cruising(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    bike = scene.add_object(
        "Bike",
        x=0.0 * METRE,
        v=decimal("5", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.stop_when(scene.watch_position(bike.id, decimal("100", METRE)))


def added_acceleration(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object(
        "Ball",
        x=decimal("100", METRE),
        v=0.0 * METRE_PER_SECOND,
        a=fall,
    )
    scene.schedule_acceleration(
        ball.id, decimal("3", SECOND), decimal("6", METRE_PER_SECOND_SQUARED)
    )
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("100", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))


def chase(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    police = scene.add_object(
        "Police car",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=decimal("3", METRE_PER_SECOND_SQUARED),
    )
    speeder = scene.add_object(
        "Speeder",
        x=0.0 * METRE,
        v=decimal("30", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.stop_when(scene.watch_meeting(police.id, speeder.id))


def head_on(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    eastbound = scene.add_object(
        "Eastbound train",
        x=0.0 * METRE,
        v=decimal("20", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    westbound = scene.add_object(
        "Westbound train",
        x=decimal("300", METRE),
        v=decimal("-10", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.stop_when(scene.watch_meeting(eastbound.id, westbound.id))


def dropped_and_thrown(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.0001", SECOND))
    dropped = scene.add_object(
        "Dropped ball",
        x=decimal("20", METRE),
        v=0.0 * METRE_PER_SECOND,
        a=fall,
    )
    thrown = scene.add_object(
        "Thrown ball",
        x=0.0 * METRE,
        v=decimal("20", METRE_PER_SECOND),
        a=fall,
    )
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("20.37", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_meeting(dropped.id, thrown.id))


def rocket(scene):
    fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.14, A0.20)
    scene.set_step_size(decimal("0.01", SECOND))
    rocket = scene.add_object(
        "Rocket",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.schedule_acceleration(
        rocket.id,
        0.0 * SECOND,
        decimal("20", METRE_PER_SECOND_SQUARED),
        until=decimal("10", SECOND),
    )
    scene.schedule_acceleration(rocket.id, decimal("10", SECOND), fall)
    scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND)
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("3036.7", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE))


def trip(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    car = scene.add_object(
        "Car",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=decimal("2", METRE_PER_SECOND_SQUARED),
    )
    scene.schedule_acceleration(
        car.id, decimal("10", SECOND), decimal("-2", METRE_PER_SECOND_SQUARED)
    )
    scene.schedule_acceleration(
        car.id, decimal("30", SECOND), decimal("-4", METRE_PER_SECOND_SQUARED)
    )
    scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND))


def _power_of_the_time(theory):
    """Evidence: the power of the time in folio 107v's table beside the law of squares, d as t^2
    from rest (A0.40). Its sigma is the slope's standard uncertainty about the fitted power law,
    as the folio's own preset gives it; the odd increments 1 : 3 : 5 : 7 are the same test,
    since they hold exactly where d is proportional to t^2."""

    def evidence(scene):
        power = GALILEO["Folio 107v, the power of the time"]
        return [(theory, decimal("2", DIMENSIONLESS), power)]

    return evidence


def _riccioli_power(theory):
    """Evidence: the power of the time in Riccioli's timed drops at Bologna (Almagestum Novum, 1651,
    p. 387) beside the law of fall, h as t^2 from rest (A0.40). A throw obeys the same law: its height
    is x0 + v0 t - 1/2 g t^2, the fall from rest with the term v0 t added, so the t^2 Riccioli tested
    is the throw's too. The air's share is the vacuum law's model error, a sourced estimate from
    Riccioli's own lag of 15 feet between two balls of one size (class IV, p. 387)."""

    def evidence(scene):
        power = TIMED_FALLS["Riccioli 1651, the power of the time in h = c n^b"]
        air = ModelError(
            Quantity(riccioli_drag_shift(), DIMENSIONLESS),
            "sourced estimate",
            "Riccioli 1651, p. 387, class IV, row 1: a 10-ounce ball 15 feet behind a 20-ounce ball "
            "of one size after 280 feet, scaled to 8 ounces as (A/m)",
        )
        return [(theory, decimal("2", DIMENSIONLESS), power, air)]

    return evidence


TIER0_PRESETS = [
    Preset(
        "BALL_DROP",
        "Ball dropped from 20 m",
        "The spec's first scenario: a ball let go from rest lands 2.02 s later at 19.8 m/s.",
        ball_drop,
        focus="Ball",
        view="vertical",
        evidence=_riccioli_power("Law of fall: height fallen as t^2 from rest"),
    ),
    Preset(
        "CAR_FROM_REST",
        "Car accelerating from rest",
        "The spec's second scenario: 2 m/s^2 for 10 s gives 20 m/s and 100 m.",
        car_from_rest,
        focus="Car",
        view="horizontal",
        no_evidence="an idealized car at a constant 2 m/s^2: the numbers are the scenario's own, and no measured run of a car is modelled",
    ),
    Preset(
        "HALVING_THE_STEP",
        "Halving the time step",
        "The spec's third scenario: the same drop at 0.1 s and 0.05 s steps lands at "
        "different moments.",
        halving_the_step,
        focus="Ball",
        view="vertical",
        compare=(decimal("0.1", SECOND), decimal("0.05", SECOND)),
        no_evidence="a method case: it shows how the step sets the answer, and no measured motion is modelled",
    ),
    Preset(
        "EULER_ERROR_GROWS",
        "Euler's error, step by step",
        "A car from rest at 2 m/s^2, stepped every 0.1 s: its position falls behind by "
        "1/2 a t dt, 0.5 m at 5 s and 1 m at 10 s, exactly the error each step declares.",
        euler_error_grows,
        focus="Car",
        view="horizontal",
        compare=(
            decimal("0.1", SECOND),
            decimal("0.05", SECOND),
            decimal("0.01", SECOND),
            decimal("0.001", SECOND),
        ),
        no_evidence="a method case: the error is the integrator's, computed from the step, and no measured motion is modelled",
    ),
    Preset(
        "TIMES_SQUARED",
        "Heights as the squares of the times",
        "Galileo: balls dropped from 4.9 m, 19.6 m and 44.1 m land at 1, 2 and 3 s.",
        times_squared,
        focus="Ball from 44.1 m",
        view="vertical",
        strobe=decimal("0.5", SECOND),
        evidence=_power_of_the_time("Law of squares: heights as t^2 from rest"),
    ),
    Preset(
        "ODD_NUMBERS",
        "Distances as the odd numbers",
        "Galileo: a falling ball covers 4.9, 14.7, 24.5 and 34.3 m in its first four "
        "seconds, as 1 : 3 : 5 : 7.",
        odd_numbers,
        focus="Ball",
        view="vertical",
        strobe=decimal("1", SECOND),
        evidence=_power_of_the_time("Odd numbers: distances in successive seconds as 1 : 3 : 5 : 7"),
    ),
    Preset(
        "THROWN_UP",
        "Ball thrown straight up",
        "Up at 14.7 m/s: it stops 11.00 m up at 1.5 s and is back at 3 s, falling at 14.7 m/s.",
        thrown_up,
        focus="Ball",
        view="vertical",
        strobe=decimal("0.25", SECOND),
        evidence=_riccioli_power("Law of fall: a throw's t^2 term, the drop's"),
    ),
    Preset(
        "LEDGE_THROW",
        "Ball thrown up from a ledge",
        "Up at 4.9 m/s from a 9.8 m ledge: it lands at 2 s; the quadratic's other root, "
        "-1 s, has a meaning too.",
        ledge_throw,
        focus="Ball",
        view="vertical",
        evidence=_riccioli_power("Law of fall: a throw's t^2 term, the drop's"),
    ),
    Preset(
        "BRAKING_CAR",
        "Car braking to a stop",
        "From 30 m/s at 6 m/s^2: stopped after 5 s and 75 m.",
        braking_car,
        focus="Car",
        view="horizontal",
        no_evidence="an idealized braking at a constant 6 m/s^2: no measured stop is modelled",
    ),
    Preset(
        "CRUISING",
        "Cruising at constant velocity",
        "A bike at 5 m/s reaches 100 m at 20 s, and forward Euler makes no error at all.",
        cruising,
        focus="Bike",
        view="horizontal",
        no_evidence="a method case: at constant velocity forward Euler makes no error, so there is no motion to measure against",
    ),
    Preset(
        "CHASE",
        "Police car and speeder",
        "A speeder at 30 m/s passes a parked police car, which sets off at 3 m/s^2: "
        "level after 20 s, 600 m on.",
        chase,
        focus="Police car",
        view="horizontal",
        no_evidence="an idealized chase at 30 m/s and 3 m/s^2: the speeds are the scenario's own, and no measured pursuit is modelled",
    ),
    Preset(
        "HEAD_ON",
        "Two trains closing head-on",
        "300 m apart at 20 m/s and 10 m/s toward each other: they meet at 10 s, 200 m "
        "from the first's start.",
        head_on,
        focus="Eastbound train",
        view="horizontal",
        no_evidence="an idealized pair of trains at constant velocities: no measured meeting is modelled",
    ),
    Preset(
        "DROPPED_AND_THROWN",
        "A dropped ball and a thrown ball meet",
        "One let go from 20 m as another is thrown up at 20 m/s: they meet at 1 s, 15.1 m "
        "up, as if nothing were falling.",
        dropped_and_thrown,
        focus="Dropped ball",
        view="vertical",
        evidence=_riccioli_power("Law of fall: both balls' t^2 term, the drop's"),
    ),
    Preset(
        "ROCKET",
        "Rocket: burn, then coast",
        "20 m/s^2 for 10 s, then -9.82 m/s^2: up to 3036.6 m at 30.366 s, down at 55.235 s.",
        rocket,
        focus="Rocket",
        view="vertical",
        no_evidence="an idealized burn of 20 m/s^2 for 10 s: the numbers are the scenario's own, and no measured flight is modelled",
    ),
    Preset(
        "TRIP",
        "Accelerate, cruise, brake",
        "2 m/s^2 for 10 s, 20 s at 20 m/s, then 4 m/s^2 of braking: stopped at 35 s, 550 m on.",
        trip,
        focus="Car",
        view="horizontal",
        no_evidence="an idealized journey with scheduled accelerations: no measured journey is modelled",
    ),
    Preset(
        "ADDED_ACCELERATION",
        "A push added to gravity",
        "A ball let go from 100 m falls at -9.82 m/s^2; 6 m/s^2 added at 3 s slows it to "
        "-3.82 m/s^2, and it lands at 4.71 s.",
        added_acceleration,
        focus="Ball",
        view="vertical",
        no_evidence="a scheduled push on an idealized fall: a choice of the scene, with no measured motion behind it",
    ),
]
