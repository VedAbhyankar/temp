"""Tier 3's presets: scenes for every kind of question work, energy and power
answer about the motions Tier 2 makes. Energy is read from each run, and
nothing in a run uses it: every scene here is Tier 2's, bodies with masses moved by
named forces and the scene's field, and the readings work out its energies
and the work each force did afterwards. Each build function calls the Scene's
public methods and nothing else, written out in full so its explainer can show
the very same code.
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
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation.presets.preset import Preset


def drop_energy(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def euler_energy_drift(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("490", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("10", SECOND))


def block_work(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
    scene.watch_velocity(block.id, decimal("5", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def thrown_up_energy(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("14.7", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def launch_energy(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        mass=decimal("1", KILOGRAM),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def same_speed_any_direction(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    for name, angle in (("Thrown down", "-30"), ("Thrown level", "0"), ("Thrown up", "30")):
        ball = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal("30", METRE)),
            v=polar(decimal("15", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
            mass=decimal("1", KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def work_by_weight(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    for name, along in (("Dropped ball", "0"), ("Thrown ball", "10")):
        ball = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal("20", METRE)),
            v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("2", KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def sideways_work(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    probe = scene.add_body(
        "Probe",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.schedule_force(
        probe.id, decimal("2", SECOND), "push", Vector2(0.0 * NEWTON, decimal("2", NEWTON))
    )
    scene.schedule_force(probe.id, decimal("7", SECOND), "push", None)
    scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
    scene.stop_at_time(decimal("12", SECOND))


def car_power(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    car = scene.add_body(
        "Car",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.set_force(car.id, "drive", Vector2(decimal("2000", NEWTON), 0.0 * NEWTON))
    scene.watch_velocity(car.id, decimal("10", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("10", SECOND))


def rocket_work(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    rocket = scene.add_body(
        "Rocket",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    scene.set_force(rocket.id, "thrust", Vector2(0.0 * NEWTON, decimal("50", NEWTON)))
    scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
    scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE, axis=1))


def braking_work(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    car = scene.add_body(
        "Car",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.set_force(car.id, "brakes", Vector2(decimal("-5000", NEWTON), 0.0 * NEWTON))
    scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND, axis=0))


def same_work_two_rates(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    for name, lane, push, ends in (
        ("Slow push", "0", "5", "2"),
        ("Fast push", "1", "20", "0.5"),
    ):
        block = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal(lane, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.set_force(block.id, "push", Vector2(decimal(push, NEWTON), 0.0 * NEWTON))
        scene.schedule_force(block.id, decimal(ends, SECOND), "push", None)
        scene.watch_position(block.id, decimal("5", METRE), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def push_apart(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    light = scene.add_body(
        "Light skater",
        x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    heavy = scene.add_body(
        "Heavy skater",
        x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_force_pair(light.id, heavy.id, "push", Vector2(decimal("-100", NEWTON), 0.0 * NEWTON))
    scene.schedule_force_pair(light.id, heavy.id, decimal("1", SECOND), "push", None)
    scene.stop_at_time(decimal("3", SECOND))


def zero_of_potential(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    for name, along, top, bottom in (
        ("Ball above the origin", "0", "20", "0"),
        ("Ball below the origin", "5", "0", "-20"),
    ):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), decimal(top, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("2", KILOGRAM),
        )
        landing = scene.watch_position(ball.id, decimal(bottom, METRE), axis=1)
    scene.stop_when(landing)


def heavy_and_light_energy(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    for name, along, mass in (("2 kg ball", "0", "2"), ("10 kg ball", "2", "10")):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), decimal("20", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def kicks_in_space(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector3(
            0.0 * METRE_PER_SECOND_SQUARED,
            decimal("-9.8", METRE_PER_SECOND_SQUARED),
            0.0 * METRE_PER_SECOND_SQUARED,
        )
    )
    for name, up, turn in (
        ("Low kick", "30", "0"),
        ("Kick turned 30 degrees", "45", "30"),
        ("High kick turned back 45 degrees", "60", "-45"),
    ):
        ball = scene.add_body(
            name,
            x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
            v=spherical(
                decimal("20", METRE_PER_SECOND),
                degrees(decimal(up, DIMENSIONLESS)),
                degrees(decimal(turn, DIMENSIONLESS)),
            ),
            mass=decimal("0.45", KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def drone_climb(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(
        Vector3(
            0.0 * METRE_PER_SECOND_SQUARED,
            decimal("-9.8", METRE_PER_SECOND_SQUARED),
            0.0 * METRE_PER_SECOND_SQUARED,
        )
    )
    drone = scene.add_body(
        "Drone",
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(
        drone.id,
        "thrust",
        Vector3(decimal("3", NEWTON), decimal("14.8", NEWTON), decimal("4", NEWTON)),
    )
    scene.schedule_force(drone.id, decimal("2", SECOND), "thrust", None)
    scene.watch_velocity(drone.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(drone.id, 0.0 * METRE, axis=1))


TIER3_PRESETS = [
    Preset(
        "DROP_ENERGY",
        "Energy of a dropped ball",
        "The spec's first Tier 3 scenario: 2 kg dropped from 20 m keeps its 392 J, kinetic plus "
        "potential, at every step, and lands with 392 J of kinetic energy, m g h.",
        drop_energy,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "EULER_ENERGY_DRIFT",
        "Euler's energy drift",
        "The spec's second: 1 kg dropped from 490 m has 48.02 J more than it started with "
        "after 10 s of 0.1 s steps, and 0.4802 J more at 1 ms steps: 1/2 m g^2 t dt.",
        euler_energy_drift,
        focus="Ball",
        view="plane",
        strobe=decimal("1", SECOND),
        compare=(decimal("0.1", SECOND), decimal("0.001", SECOND)),
        tier=3,
    ),
    Preset(
        "BLOCK_WORK",
        "Work on a pushed block",
        "The spec's third: 5 N on 1 kg for 2 s across a frictionless floor does 50 J of work, "
        "the 50 J of kinetic energy it gains; its power at the end is 50 W.",
        block_work,
        focus="Block",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=3,
    ),
    Preset(
        "THROWN_UP_ENERGY",
        "Energy of a ball thrown up",
        "1 kg thrown up at 14.7 m/s: its 108.045 J is all potential at the top, 11.025 m up at "
        "1.5 s, and all kinetic again when it is back at 3 s.",
        thrown_up_energy,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "LAUNCH_ENERGY",
        "Energy of a launched ball",
        "1 kg launched at 20 m/s and 45 degrees: at the top 100 J is still kinetic, 1/2 m v_x^2, "
        "beside 100 J of potential energy.",
        launch_energy,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "SAME_SPEED_ANY_DIRECTION",
        "One speed, any direction",
        "From a 30 m cliff at 15 m/s, thrown down, level and up at 30 degrees: all three land "
        "at 28.513 m/s, at 1.825, 2.474 and 3.355 s.",
        same_speed_any_direction,
        focus="Thrown up",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "WORK_BY_WEIGHT",
        "The weight's work, by two paths",
        "2 kg dropped and 2 kg thrown level at 10 m/s, both from 20 m: the weight does 392 J, "
        "m g h, on each.",
        work_by_weight,
        focus="Thrown ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "SIDEWAYS_WORK",
        "Work done by a sideways push",
        "1 kg gliding at 10 m/s, pushed sideways by 2 N from 2 s to 7 s: the push does 50 J, "
        "2 N over the 25 m it moves sideways.",
        sideways_work,
        focus="Probe",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=3,
    ),
    Preset(
        "CAR_POWER",
        "A car's power",
        "2000 N on a 1000 kg car for 10 s: its power, F . v, grows with its speed to 40 kW, and "
        "the 200 kJ of work is the kinetic energy it gains.",
        car_power,
        focus="Car",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=3,
    ),
    Preset(
        "ROCKET_WORK",
        "The work on a rocket",
        "50 N of thrust on 2 kg for 2 s: the thrust does 1520 J, the weight takes 595.84 J "
        "back on the way up and returns it on the way down, and it lands with 1520 J.",
        rocket_work,
        focus="Rocket",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=3,
    ),
    Preset(
        "BRAKING_WORK",
        "Braking: work taken away",
        "5000 N of braking on a 1000 kg car doing 20 m/s: the brakes do -200 kJ of work over "
        "40 m in 4 s, all its kinetic energy.",
        braking_work,
        focus="Car",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=3,
    ),
    Preset(
        "SAME_WORK_TWO_RATES",
        "One work, two powers",
        "5 N for 2 s and 20 N for 0.5 s each do 50 J on 1 kg: the same work, done four times "
        "as fast by the second push.",
        same_work_two_rates,
        focus="Fast push",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "PUSH_APART",
        "Skaters pushing apart",
        "100 N between a 50 kg and a 100 kg skater for 1 s: equal and opposite pushes do 100 J "
        "and 50 J of work.",
        push_apart,
        focus="Light skater",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=3,
    ),
    Preset(
        "ZERO_OF_POTENTIAL",
        "Where potential energy is zero",
        "2 kg falling 20 m above the origin and 2 kg falling 20 m below it: their potential "
        "energies stay 392 J apart, and each loses the same 392 J.",
        zero_of_potential,
        focus="Ball below the origin",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "HEAVY_AND_LIGHT_ENERGY",
        "Heavy and light, one speed",
        "2 kg and 10 kg dropped from 20 m: the weight does 392 J on one and 1960 J on the other, "
        "and both land at 19.799 m/s.",
        heavy_and_light_energy,
        focus="10 kg ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "KICKS_IN_SPACE",
        "Kicks in three directions",
        "0.45 kg kicked at 20 m/s, up 30, 45 and 60 degrees and turned 0, 30 and -45 degrees: "
        "each lands at 20 m/s, with the 90 J it was kicked with.",
        kicks_in_space,
        focus="Kick turned 30 degrees",
        view="solid",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
    Preset(
        "DRONE_CLIMB",
        "A drone's slanted thrust",
        "Thrust (3, 14.8, 4) N on 1 kg for 2 s: 198 J of work along all three axes against the "
        "weight's -98 J; it lands with all 198 J as kinetic energy.",
        drone_climb,
        focus="Drone",
        view="solid",
        strobe=decimal("0.25", SECOND),
        tier=3,
    ),
]
