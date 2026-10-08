"""Tier 6's thought experiments: torque, rotational mass, and the spin no one can make alone.

A satellite turns itself a quarter turn with nothing to push against: a motor
inside spins a wheel one way and the satellite turns the other, so that their
angular momenta, equal and opposite, still sum to zero. Two thrusters on a plank,
pointed opposite ways, spin it in place with its centre fixed; the same thrusters
pointed the same way move it without turning it. A light dumbbell turns as slowly
as a disc eight times as heavy, and twice as slowly as one half as long: what
resists a torque is where the mass is. Each build function calls the Scene's
public methods and nothing else, written out in full so its explainer can show
the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import NEWTON_METRE
from simulation.presets.preset import Preset


def reaction_wheel(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    centre = Vector2(0.0 * METRE, 0.0 * METRE)
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    satellite = scene.add_rigid_body(
        "Satellite",
        x=centre,
        v=at_rest,
        mass=decimal("750", KILOGRAM),
        shape=shapes.Box(decimal("2", METRE), decimal("2", METRE)),
    )
    wheel = scene.add_rigid_body(
        "Wheel",
        x=centre,
        v=at_rest,
        mass=decimal("16", KILOGRAM),
        shape=shapes.Disc(decimal("0.25", METRE)),
    )
    scene.set_torque(wheel.id, "motor", decimal("0.5", NEWTON_METRE))
    scene.set_torque(satellite.id, "motor", decimal("-0.5", NEWTON_METRE))
    scene.stop_at_time(decimal("56", SECOND))


def couple_and_push(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    spun = scene.add_rigid_body(
        "Plank turned by a couple",
        x=Vector2(0.0 * METRE, decimal("2", METRE)),
        v=at_rest,
        mass=decimal("6", KILOGRAM),
        shape=shapes.Box(decimal("2", METRE), 0.0 * METRE),
    )
    pushed = scene.add_rigid_body(
        "Plank pushed through its centre",
        x=Vector2(0.0 * METRE, decimal("-2", METRE)),
        v=at_rest,
        mass=decimal("6", KILOGRAM),
        shape=shapes.Box(decimal("2", METRE), 0.0 * METRE),
    )
    scene.set_torque(spun.id, "thrusters", decimal("2", NEWTON_METRE))
    scene.set_force(pushed.id, "thrusters", Vector2(0.0 * NEWTON, decimal("2", NEWTON)))
    scene.stop_at_time(decimal("3", SECOND))


def where_the_mass_is(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    for name, along, mass, shape in (
        ("Disc of 20 kg", "-3", "20", shapes.Disc(decimal("0.5", METRE))),
        ("Dumbbell of 2.5 kg, 2 m long", "0", "2.5", shapes.Dumbbell(decimal("2", METRE))),
        ("Dumbbell of 2.5 kg, 1 m long", "3", "2.5", shapes.Dumbbell(decimal("1", METRE))),
    ):
        body = scene.add_rigid_body(
            name,
            x=Vector2(decimal(along, METRE), 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
            shape=shape,
        )
        scene.set_torque(body.id, "motor", decimal("1", NEWTON_METRE))
    scene.stop_at_time(decimal("2", SECOND))


TIER6_THOUGHT_PRESETS = [
    Preset(
        "REACTION_WHEEL",
        "A satellite turns itself",
        "A motor inside a 750 kg satellite spins a 0.5 kg m^2 wheel up with 0.5 N m: in 56 s "
        "the wheel reaches 56 rad/s one way and the satellite turns 89.8 degrees the other, "
        "their angular momentum still zero.",
        reaction_wheel,
        focus="Satellite",
        view="plane",
        tier=6,
    ),
    Preset(
        "COUPLE_AND_PUSH",
        "A couple and a push",
        "Two 1 N thrusters at the ends of a 2 m plank: pointed opposite ways they spin it in "
        "place at 3 rad/s after 3 s, its centre fixed; pointed the same way they move another "
        "plank at 1 m/s without turning it.",
        couple_and_push,
        focus="Plank turned by a couple",
        view="plane",
        tier=6,
    ),
    Preset(
        "WHERE_THE_MASS_IS",
        "Where the mass is",
        "One torque of 1 N m for 2 s: a 20 kg disc and a 2.5 kg dumbbell 2 m long, of one "
        "moment of inertia, both reach 0.8 rad/s; the same dumbbell 1 m long reaches 3.2 rad/s.",
        where_the_mass_is,
        focus="Dumbbell of 2.5 kg, 2 m long",
        view="plane",
        tier=6,
    ),
]
