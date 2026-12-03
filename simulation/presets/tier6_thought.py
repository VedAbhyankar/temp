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

The presets the language states are built from their programs, worlds/tier6/KEY.scene (language_spec.md 11.4); the others
still have a build function, each waiting on a mechanism of the compiler (docs/lab/language_cutover.md).
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM, NEWTON  # NEWTON: names the explainers' code takes
from physics.rotation import shapes
from mathematics.units_rotation import NEWTON_METRE
from simulation.presets.preset import Preset
from simulation.presets.programs import from_programs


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


_PYTHON_PRESETS = [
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

_PRESETS = {
    preset.key: preset
    for preset in _PYTHON_PRESETS
    + from_programs(
        6,
        (
        "COUPLE_AND_PUSH",
        ),
    )
}

TIER6_THOUGHT_PRESETS = [
    _PRESETS[key]
    for key in (
        "REACTION_WHEEL",
        "COUPLE_AND_PUSH",
        "WHERE_THE_MASS_IS",
    )
]
