"""Alternate universes: scenes whose universe bends one assumption (A0.43, docs/UNIVERSES.md).

Each preset bends one rule our universe keeps, with scene.bend, and runs the scene the
rule governs. Its explainer says what goes wrong there and why our universe's law is the
one it is. Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.presets.preset import Preset


def momentum_from_nowhere(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    scene.bend("A4.3", decimal("0.5", DIMENSIONLESS))
    scene.add_body(
        "Cue ball, table",
        x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.add_body(
        "Object ball, table",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.add_body(
        "Cue ball, riding",
        x=Vector2(decimal("-0.5", METRE), decimal("0.5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.add_body(
        "Object ball, riding",
        x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
        v=Vector2(decimal("-2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.stop_at_time(decimal("0.5", SECOND))


def ball_bounces_higher(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.bend("A7.6", (decimal("0", DIMENSIONLESS), decimal("2", DIMENSIONLESS)))
    scene.set_restitution(decimal("1.2", DIMENSIONLESS))
    scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    ball = scene.add_rigid_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("1.1", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.5", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_at_time(decimal("2.2", SECOND))


def inverse_cube_spiral(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A5.3", 3)
    scene.add_body(
        "Heavy body",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.add_body(
        "Light body",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.8088", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("6", SECOND))


def cradle_that_gains(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.bend("A7.6", (decimal("0", DIMENSIONLESS), decimal("2", DIMENSIONLESS)))
    scene.set_restitution(decimal("1.1", DIMENSIONLESS))
    for k, x in enumerate(("-0.3", "0", "0.202", "0.404", "0.606")):
        scene.add_rigid_body(
            f"Disc {k + 1}",
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.1", METRE)),
        )
    scene.stop_at_time(decimal("0.5", SECOND))


UNIVERSE_PRESETS = [
    Preset(
        "MOMENTUM_FROM_NOWHERE",
        "Collisions that break momentum",
        "In a universe whose collisions are no pair, the cue ball takes back half the impulse "
        "it gives: the pair gains 0.227 kg m/s at each collision, and the energy it gains is "
        "0.302 J seen from the table and -0.151 J seen riding with the cue ball.",
        momentum_from_nowhere,
        focus="Object ball, table",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "BALL_BOUNCES_HIGHER",
        "A ball bounces higher each time",
        "In a universe whose restitution may pass 1, a 0.5 kg ball dropped from 1 m onto a "
        "floor with e = 1.2 rises to 1.44 m, then 2.07 m: each contact gives it 44% more "
        "kinetic energy, from nowhere.",
        ball_bounces_higher,
        focus="Ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "INVERSE_CUBE_SPIRAL",
        "Inverse-cube gravity: the orbit spirals in",
        "In a universe whose gravitation falls as 1 / r³, a body launched at 99% of the "
        "circular speed 1 m from a 10¹⁰ kg body does not swing out and back: it spirals in, "
        "down to 0.723 m in 6 s, and would reach the centre at 8.68 s. Every conservation law "
        "is kept.",
        inverse_cube_spiral,
        focus="Light body",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=5,
    ),
    Preset(
        "CRADLE_THAT_GAINS",
        "A cradle that gains energy",
        "A Newton's cradle of five discs in a universe where restitution may pass 1, set at "
        "1.1: the last disc leaves at 1.2155 m/s from a striker at 1 m/s, the others recoil "
        "and strike again, and the row's energy grows while its momentum stays 1 kg m/s.",
        cradle_that_gains,
        focus="Disc 5",
        view="plane",
        tier=7,
    ),
]
