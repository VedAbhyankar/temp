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
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector, Vector2
from engine.tier2_dynamics.closed_form import RESISTANCE
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.fields import PER_SECOND
from engine.tier6_rotation import shapes
from engine.tier9_oscillation.units import LIGHT, STIFFNESS
from simulation.presets.evidence import (
    aristotle_power,
    changing_g,
    inertia_anisotropy,
    negative_mass_fall,
)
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
    scene.set_step_size(decimal("0.002", SECOND))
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


def growing_g(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A5.2", decimal("0.02", PER_SECOND))
    scene.add_body(
        "Heavy body",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.add_body(
        "Light body",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.81696", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("20", SECOND))


def aristotles_world(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    scene.bend("A2.3", decimal("10", RESISTANCE))
    for name, mass, x in (("Light stone", "1", "0"), ("Heavy stone", "2", "1")):
        scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), decimal("10", METRE)),
            v=Vector2(decimal("10", METRE_PER_SECOND), decimal("10", METRE_PER_SECOND)),
            mass=decimal(mass, KILOGRAM),
        )
    scene.stop_at_time(decimal("4", SECOND))


def four_axes_orbits(scene):
    scene.bend("A1.14", 4)
    scene.set_axes(4)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    scene.add_body(
        "Heavy body",
        x=Vector(zero, zero, zero, zero),
        v=Vector(still, still, still, still),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.add_body(
        "Slow body, x-y plane",
        x=Vector(decimal("1", METRE), zero, zero, zero),
        v=Vector(still, decimal("0.8088", METRE_PER_SECOND), still, still),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_body(
        "Fast body, z-w plane",
        x=Vector(zero, zero, decimal("1", METRE), zero),
        v=Vector(still, still, still, decimal("0.8251", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("6", SECOND))


def directional_inertia(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.bend("A2.21", decimal("0.5", DIMENSIONLESS))
    half = decimal("0.70710678118654752", NEWTON)
    pushes = {
        "Along x": (decimal("1", NEWTON), 0.0 * NEWTON),
        "Along y": (0.0 * NEWTON, decimal("1", NEWTON)),
        "At 45 degrees": (half, half),
    }
    for row, (name, push) in enumerate(pushes.items()):
        body = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal(str(-row), METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.set_force(body.id, "push", Vector2(*push))
    scene.stop_at_time(decimal("2", SECOND))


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
    scene.stop_at_time(decimal("1", SECOND))


def negative_stiffness(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.bend("A9.1", "either sign")
    for name, height, stiffness in (("Pulls back", "0.5", "100"), ("Pushes away", "-0.5", "-100")):
        block = scene.add_body(
            name,
            x=Vector2(decimal("1.001", METRE), decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.add_spring(
            f"{name} spring",
            block.id,
            decimal(stiffness, STIFFNESS),
            anchor=Vector2(0.0 * METRE, decimal(height, METRE)),
            rest_length=decimal("1", METRE),
        )
    scene.stop_at_time(decimal("0.5", SECOND))


def sound_faster_than_light(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.bend("A9.26", "any speed")
    length, bead = decimal("384400000", METRE), decimal("1000", KILOGRAM)
    spacing = length * (1.0 / 19)
    sound = LIGHT * 10.0
    ids = scene.add_chain(
        "Rod",
        20,
        Vector2(0.0 * METRE, 0.0 * METRE),
        Vector2(length, 0.0 * METRE),
        bead,
        bead * (sound / spacing) * (sound / spacing),
        ends="free",
    )
    scene.set_velocity(ids[0], Vector2(decimal("1000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
    scene.add_object(
        "Light",
        x=Vector2(0.0 * METRE, decimal("-20000000", METRE)),
        v=Vector2(LIGHT, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.watch_arrival(ids[-1], decimal("1", METRE), axis=0)
    scene.stop_at_time(decimal("0.3", SECOND))


def manhattan_speeds(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A1.26", "manhattan")
    scene.add_body(
        "Heavy body",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.add_body(
        "Turning body",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.81696", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("2", SECOND))


def glancing_hit_without_the_third_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.bend("A4.3", decimal("0.5", DIMENSIONLESS))
    scene.add_rigid_body(
        "Cue ball",
        x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        shape=shapes.Disc(decimal("0.0285", METRE)),
    )
    scene.add_rigid_body(
        "Object ball",
        x=Vector2(0.0 * METRE, decimal("-0.0285", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        shape=shapes.Disc(decimal("0.0285", METRE)),
    )
    scene.stop_at_time(decimal("0.5", SECOND))


def negative_mass_runaway(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A2.2", "either")
    scene.add_body(
        "Negative mass",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("-1e10", KILOGRAM),
    )
    scene.add_body(
        "Positive mass",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.stop_at_time(decimal("10", SECOND))


def negative_mass_collision(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_collisions("elastic")
    scene.bend("A2.2", "either")
    scene.add_body(
        "Negative mass",
        x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
        v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("-1", KILOGRAM),
        radius=decimal("0.1", METRE),
    )
    scene.add_body(
        "Positive mass",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        radius=decimal("0.1", METRE),
    )
    scene.stop_at_time(decimal("1", SECOND))


def negative_mass_on_a_spring(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.bend("A2.2", "either")
    for name, height, mass in (("Positive block", "0.5", "1"), ("Negative block", "-0.5", "-1")):
        block = scene.add_body(
            name,
            x=Vector2(decimal("1.001", METRE), decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
        )
        scene.add_spring(
            f"{name}'s spring",
            block.id,
            decimal("100", STIFFNESS),
            anchor=Vector2(0.0 * METRE, decimal(height, METRE)),
            rest_length=decimal("1", METRE),
        )
    scene.stop_at_time(decimal("0.5", SECOND))


def forward_drive(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A2.2", "either")
    scene.add_body(
        "Negative drive",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("-2e10", KILOGRAM),
    )
    scene.add_body(
        "Craft",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.stop_at_time(decimal("10", SECOND))


DESCARTES_PAIRS = (
    # (name, size and speed of a, size and speed of b): a on the left, closing; a's motion first
    ("Rule 1", (1.0, 2.0), (1.0, -2.0)),
    ("Rule 2", (2.0, 2.0), (1.0, -2.0)),
    ("Rule 3", (1.0, 4.0), (1.0, -6.0)),  # art. 48's own numbers: C at 4, B at 6, head on
    ("Rule 4", (1.0, 3.0), (2.0, 0.0)),
    ("Rule 5", (2.0, 3.0), (1.0, 0.0)),
    ("Rule 6", (1.0, 4.0), (1.0, 0.0)),
    ("Rule 7, i", (1.0, 5.0), (2.0, 2.0)),
    ("Rule 7, ii", (1.0, 3.0), (2.0, 2.0)),
    ("Rule 7, the tie", (1.0, 4.0), (2.0, 2.0)),  # exactly twice as fast: B rebounds (art. 52)
)  # fmt: skip


def descartes_rules_of_impact(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    scene.bend("A4.16", "descartes")
    for row, (name, (ma, ua), (mb, ub)) in enumerate(DESCARTES_PAIRS):
        y = decimal(str(2.0 * row), METRE)  # each pair on its own line, 2 m apart
        for label, x, mass, v, side in (
            ("a", "-0.5", ma, ua, "left"), ("b", "0.5", mb, ub, "right"),
        ):  # fmt: skip
            scene.add_body(
                f"{name}, {label} ({side})",
                x=Vector2(decimal(x, METRE), y),
                v=Vector2(decimal(str(v), METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                mass=decimal(str(mass), KILOGRAM),
                radius=decimal("0.4", METRE),
            )  # fmt: skip
    scene.stop_at_time(decimal("0.3", SECOND))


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
        "GLANCING_HIT_WITHOUT_THE_THIRD_LAW",
        "A glancing hit whose impulses are no pair",
        "In a universe whose contact impulses are no pair, a cue ball at 2 m/s strikes an "
        "object ball half a ball off centre and takes back half the impulse it gives: the two "
        "balls part at 60 degrees, where every billiard table shows 90, and the pair "
        "gains 0.196 kg m/s and 0.227 J.",
        glancing_hit_without_the_third_law,
        focus="Object ball",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=7,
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
        "GROWING_G",
        "Newton's constant grows: the orbit draws in",
        "In a universe whose G grows as exp(0.02 t / 1 s), a 1 kg body on a circular orbit 1 m "
        "from a 10¹⁰ kg body draws in as G grows, keeping r G: by 20 s G is 1.49 times its "
        "start and the body circles at 0.669 m, within 0.2% of 1 m × exp(-0.4), its year down "
        "from 7.69 s to 3.46 s.",
        growing_g,
        evidence=changing_g,
        focus="Light body",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=5,
    ),
    Preset(
        "ARISTOTLES_WORLD",
        "Aristotle's world: a thrown stone falls straight down",
        "In Aristotle's world, v = F / R in a medium of 10 kg/s: stones of 1 kg and 2 kg thrown "
        "at 10 m/s across and 10 m/s up lose the throw at once and fall straight down at 0.982 "
        "and 1.964 m/s, equal distances in equal times; Galileo's folio 107v gives d as t^2.01, "
        "and refutes the law by 278 standard deviations.",
        aristotles_world,
        evidence=aristotle_power,
        focus="Heavy stone",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "FOUR_AXES_ORBITS",
        "A space of four axes: no orbit holds",
        "In a universe of four axes Gauss's law makes gravitation fall as 1 / r³. Two bodies "
        "launched 1 m from 10¹⁰ kg at 99% and 101% of the circular speed, in the x-y and z-w "
        "planes, part for good: by 6 s one has spiralled in to 0.723 m and the other out to "
        "1.217 m. No bound orbit is stable, as Ehrenfest showed in 1917.",
        four_axes_orbits,
        focus="Slow body, x-y plane",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=5,
    ),
    Preset(
        "DIRECTIONAL_INERTIA",
        "Inertia that depends on direction",
        "In a universe whose inertia along y is 1.5 times that along x, three 1 kg bodies are "
        "pushed with 1 N: along x at 1 m/s², along y at 0.667 m/s², and the one pushed at 45 "
        "degrees accelerates at 33.7 degrees. Drever's nuclear precession bounds the "
        "anisotropy below 5e-23.",
        directional_inertia,
        evidence=inertia_anisotropy,
        focus="At 45 degrees",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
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
    Preset(
        "NEGATIVE_STIFFNESS",
        "Springs that push away",
        "In a universe whose springs may have a stiffness below zero, a 1 kg block nudged 1 mm "
        "off the rest length of a -100 N/m spring does not swing: it runs away as "
        "1 mm cosh 10t, 74.2 mm by 0.5 s, while its twin on +100 N/m swings within 1 mm.",
        negative_stiffness,
        focus="Pushes away",
        view="plane",
        tier=9,
    ),
    Preset(
        "SOUND_FASTER_THAN_LIGHT",
        "A rod to the Moon, its sound faster than light",
        "In a universe whose speed of sound may pass c, a rod as long as the Moon is far, "
        "carrying sound at 10 c, is struck at one end: its far end moves 0.128 s later, while "
        "light takes 1.28 s and the sound of steel would take 20.5 hours.",
        sound_faster_than_light,
        focus="Rod 20",
        view="horizontal",
        tier=9,
    ),
    Preset(
        "MANHATTAN_SPEEDS",
        "Speeds by the Manhattan norm",
        "In a universe whose distances are Euclid's and whose vector lengths are Manhattan's, a "
        "1 kg body on a circular orbit keeps its Euclidean speed of 0.817 m/s, yet its speed "
        "reads 0.817 m/s heading north and 1.155 m/s heading north-west, and its kinetic "
        "energy doubles from 0.334 J to 0.667 J with no work done.",
        manhattan_speeds,
        focus="Turning body",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=5,
    ),
    Preset(
        "NEGATIVE_MASS_RUNAWAY",
        "A negative mass chases a positive one",
        "In a universe whose masses may be negative, a body of -10¹⁰ kg and one of +10¹⁰ kg "
        "start at rest 1 m apart. The positive mass is pushed away and the negative mass pulled "
        "after it; both speed up at 0.667 m/s², to 6.67 m/s in 10 s, 1 m apart throughout, their "
        "momentum and energy kept at zero.",
        negative_mass_runaway,
        evidence=negative_mass_fall,
        focus="Positive mass",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=5,  # A2.2 is bent, but the chase needs gravitation between bodies, Tier 5's
    ),
    Preset(
        "NEGATIVE_MASS_COLLISION",
        "A negative mass strikes a positive one",
        "In a universe whose masses may be negative, a -1 kg body at 1 m/s strikes a 2 kg body "
        "at rest, elastically: both move off along -x, the striker at 3 m/s and the struck body "
        "at 2 m/s, its momentum -1 kg m/s and kinetic energy -0.5 J kept. A pair whose masses "
        "sum to zero has no outcome, and is refused.",
        negative_mass_collision,
        focus="Positive mass",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=4,  # A2.2 is bent, but the collision is Tier 4's
    ),
    Preset(
        "NEGATIVE_MASS_ON_A_SPRING",
        "A negative mass on a spring runs away",
        "In a universe whose masses may be negative, a -1 kg block let go 1 mm past the rest "
        "length of a 100 N/m spring accelerates against the spring's pull: it runs away as "
        "1 mm cosh 10t, 74.2 mm by 0.5 s, its kinetic energy -0.275 J beside the spring's "
        "+0.275 J, while its +1 kg twin swings within 1 mm.",
        negative_mass_on_a_spring,
        focus="Negative block",
        view="plane",
        tier=9,  # A2.2 is bent, but the spring is Tier 9's
    ),
    Preset(
        "FORWARD_DRIVE",
        "Forward's negative-matter drive, its masses unequal",
        "Forward's 1990 drive, Bondi's pair with the masses unequal: a -2e10 kg drive 1 m "
        "behind a +1e10 kg craft. Both move along +x, the craft twice as fast; the gap opens, "
        "and by 10 s the craft is at 2.19 m/s, approaching its limit of 2.31 m/s, the pair's "
        "centre of mass still at -1 m.",
        forward_drive,
        focus="Craft",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=5,  # A2.2 is bent, but the pull between the two is Tier 5's
    ),
    Preset(
        "DESCARTES_RULES_OF_IMPACT",
        "Descartes's rules of impact: the quantity of motion kept, the momentum lost",
        "In a universe that collides bodies by Descartes's seven rules (Principia philosophiae, "
        "1644, Part II, arts. 46 to 52), eight pairs of bodies on a line meet: rule 4 has a "
        "moving 1 kg body at 3 m/s rebound from a 2 kg body at rest, which does not move; the "
        "scalar quantity of motion is kept in every pair and the vector momentum is not.",
        descartes_rules_of_impact,
        focus="Rule 4, b (right)",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
]
