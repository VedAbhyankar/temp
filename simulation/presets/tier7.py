"""Tier 7's presets: shapes that touch, and the impulses at their contact points.

The spec's four acceptance scenarios: a ball bounces on a floor on the Earth, back to
its height at e = 1 and each time a quarter as high at e = 0.5; a box lands on its
corner and starts to turn; two discs meet off centre; three stacked boxes sink and
tilt, measured as Tier 8's trigger. Each build function calls the Scene's public
methods and nothing else, so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from simulation.presets.preset import Preset


def ball_bounces_back(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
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
    scene.stop_at_time(decimal("2.3", SECOND))


def ball_bounces_lower(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0.5", DIMENSIONLESS))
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
    scene.stop_at_time(decimal("1.2", SECOND))


def box_lands_on_a_corner(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0.5", DIMENSIONLESS))
    scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    scene.add_rigid_body(
        "Box",
        x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
        orientation=angles.degrees(decimal("30", DIMENSIONLESS)),
    )
    scene.stop_at_time(decimal("0.3", SECOND))


def discs_meet_off_centre(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    scene.add_rigid_body(
        "Spinning disc",
        x=Vector2(decimal("-1", METRE), decimal("0.05", METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
        omega=decimal("5", RADIAN_PER_SECOND),
    )
    scene.add_rigid_body(
        "Disc at rest",
        x=Vector2(0.0 * METRE, decimal("-0.05", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.stop_at_time(decimal("1", SECOND))


def three_box_stack(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    for name, height in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5")):
        scene.add_rigid_body(
            name,
            x=Vector2(0.0 * METRE, decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
        )
    scene.stop_at_time(decimal("0.2", SECOND))


TIER7_PRESETS = [
    Preset(
        "BALL_BOUNCES_BACK",
        "A ball bounces back to its height",
        "A 0.5 kg ball dropped from 1 m onto a floor on the Earth with e = 1 rises back to "
        "1 m after every bounce: the floor's push gives back the speed it met.",
        ball_bounces_back,
        focus="Ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "BALL_BOUNCES_LOWER",
        "Each bounce a quarter as high",
        "The same ball with e = 0.5 rises to 0.25 m, then 0.0625 m, then 0.0156 m: each "
        "bounce keeps half the speed and a quarter of the height, h' = e² h.",
        ball_bounces_lower,
        focus="Ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "BOX_LANDS_ON_A_CORNER",
        "A box lands on its corner",
        "A 2 kg box tilted 30° falls 0.27 m onto its lowest corner: the floor's push, off "
        "its centre, sets it spinning clockwise at 14.4 rad/s.",
        box_lands_on_a_corner,
        focus="Box",
        view="plane",
        tier=7,
    ),
    Preset(
        "DISCS_MEET_OFF_CENTRE",
        "Two discs meet off centre",
        "A spinning disc at 2 m/s strikes a disc at rest 0.1 m off centre with e = 1: the "
        "pair keeps its momentum, its angular momentum and its energy, and each keeps its "
        "spin, since the push passes through both centres.",
        discs_meet_off_centre,
        focus="Disc at rest",
        view="plane",
        tier=7,
    ),
    Preset(
        "THREE_BOX_STACK",
        "Three stacked boxes drift",
        "Three 1 kg boxes stacked on a floor should rest. Solved one contact at a time with "
        "no memory between steps, the top box sinks 0.5 mm and tilts in 0.2 s, and the "
        "ranges grow until the run can no longer place the boxes: Tier 8's trigger.",
        three_box_stack,
        focus="Box 3",
        view="plane",
        tier=7,
    ),
]
