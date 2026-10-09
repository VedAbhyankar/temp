"""Billiards: the cue ball that slides then rolls, follow, stun and draw, and the break.

Two views of the one table. Seen from the side, a ball on the cloth slides under friction
until its speed is ω R and then rolls, and its spin at a blow decides where it goes after
(Tier 6's turning, Tier 7's contacts, Tier 8's friction). Seen from above, the break shares
the cue ball's energy among fifteen balls through Tier 7's frictionless contacts. Each build
calls the Scene's public methods alone, so its explainer can show the same code.
Derivation: docs/tier_notes/tier8.md, "A cue ball slides, then rolls"; docs/tier_notes/tier7.md,
"The break".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from simulation.presets.preset import Preset

RADIUS = decimal("0.028575", METRE)  # 2 1/4 inches, a pool ball's diameter, halved
MASS = decimal("0.17", KILOGRAM)  # 6 ounces
CLOTH = decimal("0.2", DIMENSIONLESS)  # the ball's sliding friction on the cloth, chosen
BALLS = decimal("0.95", DIMENSIONLESS)  # the restitution between two balls, chosen
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _table_from_the_side(scene):
    """The side view: the Earth's pull, contacts solved with friction, the cloth's row."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.set_solver("tier 8")
    scene.set_friction("cloth", "ball", CLOTH, CLOTH)


def _cloth(scene, name, height):
    """A static bed of cloth 4 m long whose top lies at `height`."""
    cloth = scene.add_static_body(
        name,
        x=Vector2(0.0 * METRE, height - decimal("0.05", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("0.1", METRE)),
    )
    scene.set_surface(cloth.id, "cloth")
    return cloth


def _ball(scene, name, x, height, speed, omega):
    """A pool ball resting on the cloth whose top is at `height`."""
    ball = scene.add_rigid_body(
        name,
        x=Vector2(x, height + RADIUS),
        v=Vector2(speed, 0.0 * METRE_PER_SECOND),
        mass=MASS,
        shape=shapes.Ball(RADIUS),
        omega=omega,
    )
    scene.set_surface(ball.id, "ball")
    return ball


def cue_ball_slides_then_rolls(scene):
    _table_from_the_side(scene)
    _cloth(scene, "Cloth", 0.0 * METRE)
    start = decimal("2", METRE_PER_SECOND)  # struck at its centre's height: no spin
    _ball(scene, "Cue ball", decimal("-1.5", METRE), 0.0 * METRE, start, 0.0 * RADIAN_PER_SECOND)
    scene.stop_at_time(decimal("0.4", SECOND))


def follow_stun_draw(scene):
    _table_from_the_side(scene)
    speed = decimal("1.5", METRE_PER_SECOND)
    rolling = speed / RADIUS  # ω R = v: the cue ball rolls (a turn clockwise is below zero)
    for row, height, omega in (("Follow", "0.4", -rolling), ("Stun", "0.2", 0.0 * rolling),
                               ("Draw", "0", rolling)):  # fmt: skip
        top = decimal(height, METRE)
        _cloth(scene, f"{row} cloth", top)
        cue = _ball(scene, f"{row} cue ball", decimal("-0.06", METRE), top, speed, omega)
        struck = _ball(scene, f"{row} object ball", 0.0 * METRE, top, 0.0 * speed, 0.0 * omega)
        scene.set_pair_restitution(cue.id, struck.id, BALLS)
    scene.stop_at_time(decimal("0.5", SECOND))


def the_break(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00002", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(BALLS)
    gap = decimal("0.002", METRE)  # each ball 2 mm clear of its neighbours
    pitch = RADIUS * 2.0 + gap  # centre to centre along a row
    row_step = pitch * sqrt(decimal("3", DIMENSIONLESS)) * 0.5  # the rows' spacing
    number = 1
    for row in range(5):
        for k in range(row + 1):
            place = Vector2(row_step * float(row), pitch * (float(k) - 0.5 * float(row)))
            scene.add_rigid_body(
                f"Ball {number}", x=place, v=STILL, mass=MASS, shape=shapes.Ball(RADIUS)
            )
            number += 1
    scene.add_rigid_body(
        "Cue ball",
        x=Vector2(decimal("-0.1", METRE), 0.0 * METRE),
        v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=MASS,
        shape=shapes.Ball(RADIUS),
    )
    scene.stop_at_time(decimal("0.03", SECOND))


TIER8_BILLIARDS_PRESETS = [
    Preset(
        "CUE_BALL_SLIDES_THEN_ROLLS",
        "A cue ball slides, then rolls",
        "A pool ball struck at the height of its centre leaves the cue at 2 m/s without spin. "
        "The cloth's friction slows it and spins it up until its speed is ω R, at 0.291 s, and "
        "from then on it rolls at 5/7 of 2 m/s, 1.4286 m/s, whatever the friction.",
        cue_ball_slides_then_rolls,
        focus="Cue ball",
        view="plane",
        tier=8,
    ),
    Preset(
        "FOLLOW_STUN_DRAW",
        "Follow, stun and draw",
        "Three cue balls meet an object ball head on at 1.5 m/s: one rolling, one sliding "
        "without spin, one with backspin. Each passes nearly all its speed on and keeps its "
        "spin, and the cloth turns the spin into motion: the first follows the object ball, "
        "the second stops, the third draws back.",
        follow_stun_draw,
        focus="Draw cue ball",
        view="plane",
        tier=8,
    ),
]

TIER7_BILLIARDS_PRESETS = [
    Preset(
        "THE_BREAK",
        "The break",
        "A cue ball at 5 m/s strikes a rack of fifteen balls 2 mm apart, seen from above on a "
        "table without friction. The blow runs down the rack's two edges to the corner balls, "
        "which leave with 48% of the energy each; 23% of the 2.125 J turns to heat, and six "
        "balls are never touched.",
        the_break,
        focus="Ball 1",
        view="plane",
        tier=7,
    ),
]
