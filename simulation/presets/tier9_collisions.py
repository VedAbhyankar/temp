"""Tier 9's collision presets: bodies that yield, set beside Tier 4's and Tier 7's rigid ones.

A rigid collision is an impulse at one instant (A7.21); a deformable one is a force spread
over a contact time, Hertz's between two balls or a spring's inside a chain of masses
(A9.12, A9.13). Each build function calls the Scene's public methods and nothing else, so
its explainer can show the very same code. Derivations: the explainers, and
docs/tier_notes/tier9.md, "Collisions that take time".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier9_oscillation.units import STIFFNESS
from simulation.presets.preset import Preset

PASCAL = NEWTON / (METRE * METRE)


def _steel_balls(scene, row, y, law):
    """Two 25 mm steel balls, A at 1 m/s 0.01 mm short of touching B at rest; `law` "rigid"
    collides them at once (A4.6), "hertz" through Hertz's contact (A9.12)."""
    radius = decimal("0.0125", METRE)
    mass = decimal("0.0642", KILOGRAM)  # 7850 kg/m^3 x (4/3) pi (12.5 mm)^3
    ids = []
    for side, x, v in (("A", "-0.02501", "1"), ("B", "0", "0")):
        ball = scene.add_body(
            f"{row} {side}",
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(v, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=mass,
            radius=radius if law == "rigid" else None,
        )
        ids.append(ball.id)
    if law == "hertz":
        scene.add_contact_spring(
            f"{row} contact",
            ids[0],
            radius * 2.0,
            second_id=ids[1],
            law="hertz",
            modulus=decimal("1.0989e11", PASCAL),  # E* = E / (2 (1 - nu^2)), steel on steel
            radius=radius * 0.5,  # R* = R / 2
        )
    return ids


def _bar(scene, name, count, start, speed, y, segment, stiffness, spacing):
    """A steel bar of `count` masses `spacing` apart from x = `start`, all moving at `speed`."""
    ids = []
    for j in range(count):
        ids.append(
            scene.add_body(
                f"{name} {j + 1}",
                x=Vector2(start + spacing * float(j), decimal(y, METRE)),
                v=Vector2(speed, 0.0 * METRE_PER_SECOND),
                mass=segment,
            ).id
        )
    for j in range(count - 1):
        scene.add_spring(f"{name} spring {j + 1}", ids[j], stiffness, second_id=ids[j + 1])
    return ids


def rigid_against_deformable(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000002", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_collisions("elastic")
    _steel_balls(scene, "Rigid ball", "0.1", "rigid")
    _steel_balls(scene, "Hertz ball", "0.05", "hertz")
    spacing = decimal("0.025", METRE)
    segment = decimal("0.01", KILOGRAM)
    sound = decimal("5000", METRE_PER_SECOND)  # a chosen speed of sound, near steel's
    stiffness = segment * sound * sound / (spacing * spacing)  # c = s sqrt(k / m)
    one = decimal("1", METRE_PER_SECOND)
    short = _bar(scene, "Short bar", 5, decimal("-0.12501", METRE), one, "-0.05",
                 segment, stiffness, spacing)  # fmt: skip
    long = _bar(scene, "Long bar", 10, 0.0 * METRE, 0.0 * METRE_PER_SECOND, "-0.05",
                segment, stiffness, spacing)  # fmt: skip
    scene.add_contact_spring("Bars' contact", short[-1], spacing, second_id=long[0],
                             stiffness=stiffness)  # fmt: skip
    scene.stop_at_time(decimal("0.00016", SECOND))


def _cradle(scene, row, y, gap, law):
    """Five 25 mm steel balls `gap` apart in a row at height `y`, the first at 0.5 m/s; `law`
    "rigid" collides them at once (A4.6), "hertz" through Hertz's contacts (A9.12)."""
    radius = decimal("0.0125", METRE)
    pitch = radius * 2.0 + gap
    early = decimal("0.00001", METRE)  # the striker 0.01 mm short of its gap
    ids = []
    for j in range(5):
        speed = decimal("0.5", METRE_PER_SECOND) if j == 0 else 0.0 * METRE_PER_SECOND
        ball = scene.add_body(
            f"{row} {j + 1}",
            x=Vector2(pitch * float(j) - early * float(j == 0), decimal(y, METRE)),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            mass=decimal("0.0642", KILOGRAM),
            radius=radius if law == "rigid" else None,
        )
        ids.append(ball.id)
    for j in range(4 if law == "hertz" else 0):
        scene.add_contact_spring(
            f"{row} contact {j + 1}",
            ids[j],
            radius * 2.0,
            second_id=ids[j + 1],
            law="hertz",
            modulus=decimal("1.0989e11", PASCAL),
            radius=radius * 0.5,
        )


def steel_cradle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_collisions("elastic")
    _cradle(scene, "Rigid", "0.06", decimal("0.0001", METRE), "rigid")
    _cradle(scene, "Gaps", "0.03", decimal("0.0001", METRE), "hertz")
    _cradle(scene, "Touching", "0", 0.0 * METRE, "hertz")
    scene.stop_at_time(decimal("0.0014", SECOND))


TIER9_COLLISION_PRESETS = [
    Preset(
        "RIGID_AGAINST_DEFORMABLE",
        "Rigid against deformable",
        "Two 25 mm steel balls meet at 1 m/s: rigid, the blow is one instant; through "
        "Hertz's contact it lasts 77 µs and peaks at 1.54 kN, and the balls leave as the rigid "
        "ones do. A short steel bar striking a long one stops, where rigid bars predict a "
        "rebound: half the energy stays in the long bar as vibration.",
        rigid_against_deformable,
        focus="Hertz ball B",
        view="horizontal",
        tier=9,
    ),
    Preset(
        "STEEL_CRADLE",
        "A cradle of steel balls",
        "Five 25 mm steel balls struck at 0.5 m/s: rigid, or with Hertz's contacts and 0.1 mm "
        "gaps, the last leaves alone at 0.5 m/s; touching, the blow spreads and the last two "
        "leave with the first ones drifting back, the real cradle's spread.",
        steel_cradle,
        focus="Touching 5",
        view="horizontal",
        tier=9,
    ),
]
