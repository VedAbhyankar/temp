"""Tier 7's presets: shapes that touch, and the impulses at their contact points.

A ball bounces on a floor on the Earth, back to its height at e = 1 and each time a
quarter as high at e = 0.5; a box lands on its corner and spins; two discs meet off
centre; three stacked boxes drift. Then the wacky ones: a Newton's cradle, a superball
in a closed box, a pool break, a spinning box off a wall, the bounce on the Moon, a
bean bag that skates, and two pucks that strike a box at its end and at its centre.
Each build function calls the Scene's public methods and nothing else, written out in
full so its explainer can show the very same code.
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


def newtons_cradle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    for k, x in enumerate(("-0.3", "0", "0.202", "0.404", "0.606")):
        scene.add_rigid_body(
            f"Disc {k + 1}",
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.1", METRE)),
        )
    scene.stop_at_time(decimal("0.5", SECOND))


def superball_in_a_box(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    for name, x, y, width, height in (
        ("Floor", "0", "-0.25", "3.4", "0.5"),
        ("Ceiling", "0", "1.45", "3.4", "0.5"),
        ("Left wall", "-1.75", "0.6", "0.5", "1.7"),
        ("Right wall", "1.75", "0.6", "0.5", "1.7"),
    ):
        scene.add_static_body(
            name,
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            shape=shapes.Box(decimal(width, METRE), decimal(height, METRE)),
        )
    scene.add_rigid_body(
        "Superball",
        x=Vector2(decimal("-1", METRE), decimal("0.5", METRE)),
        v=Vector2(decimal("4", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
        mass=decimal("0.1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.stop_at_time(decimal("2", SECOND))


def pool_break(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00005", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0.95", DIMENSIONLESS))
    scene.add_rigid_body(
        "Cue ball",
        x=Vector2(decimal("-0.3", METRE), 0.0 * METRE),
        v=Vector2(decimal("4", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        shape=shapes.Disc(decimal("0.0286", METRE)),
    )
    rack = (
        ("0", "0"),
        ("0.0500", "0.0289"), ("0.0500", "-0.0289"),
        ("0.1000", "0.0578"), ("0.1000", "0"), ("0.1000", "-0.0578"),
    )  # fmt: skip
    for k, (x, y) in enumerate(rack):
        scene.add_rigid_body(
            f"Ball {k + 1}",
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("0.17", KILOGRAM),
            shape=shapes.Disc(decimal("0.0286", METRE)),
        )
    scene.stop_at_time(decimal("0.25", SECOND))


def box_spins_off_a_wall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    scene.add_static_body(
        "Wall",
        x=Vector2(decimal("1.1", METRE), 0.0 * METRE),
        shape=shapes.Box(decimal("0.2", METRE), decimal("3", METRE)),
    )
    scene.add_rigid_body(
        "Box",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
        omega=decimal("6", RADIAN_PER_SECOND),
    )
    scene.stop_at_time(decimal("1", SECOND))


def ball_bounces_on_the_moon(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_planet("moon")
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
    scene.stop_at_time(decimal("3", SECOND))


def bean_bag(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(0.0 * DIMENSIONLESS)
    scene.add_static_body(
        "Floor",
        x=Vector2(decimal("1", METRE), decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("6", METRE), decimal("1", METRE)),
    )
    scene.add_rigid_body(
        "Bean bag",
        x=Vector2(decimal("-1", METRE), decimal("1.1", METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.3", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.stop_at_time(decimal("1", SECOND))


def pucks_at_the_end_and_the_centre(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    for name, y in (("Struck at its end", "1"), ("Struck at its centre", "-1")):
        scene.add_rigid_body(
            name,
            x=Vector2(0.0 * METRE, decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("1", METRE), decimal("0.2", METRE)),
        )
    for name, x, y in (("Puck at the end", "0.4", "0.3"), ("Puck at the centre", "0", "-1.7")):
        scene.add_rigid_body(
            name,
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, decimal("2", METRE_PER_SECOND)),
            mass=decimal("0.2", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
    scene.stop_at_time(decimal("1", SECOND))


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
    Preset(
        "NEWTONS_CRADLE",
        "A Newton's cradle of discs",
        "Five 1 kg discs in a row, 2 mm apart: the first, at 1 m/s, stops dead, and the "
        "last leaves at 1 m/s. Equal masses at e = 1 swap their velocities, one pair at a "
        "time down the row.",
        newtons_cradle,
        focus="Disc 5",
        view="plane",
        tier=7,
    ),
    Preset(
        "SUPERBALL_IN_A_BOX",
        "A superball in a closed box",
        "A superball with e = 1 thrown inside a box of four walls on the Earth bounces "
        "off floor, walls and ceiling; its energy stays where it began.",
        superball_in_a_box,
        focus="Superball",
        view="plane",
        tier=7,
    ),
    Preset(
        "POOL_BREAK",
        "A pool break",
        "A cue ball at 4 m/s breaks a rack of six balls with e = 0.95: the momentum spreads "
        "through the rack and the energy falls a little at every contact.",
        pool_break,
        focus="Cue ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "BOX_SPINS_OFF_A_WALL",
        "A spinning box off a wall",
        "A box sliding at 2 m/s and spinning at 6 rad/s strikes a wall with a corner and "
        "leaves with its spin changed by the blow at that corner.",
        box_spins_off_a_wall,
        focus="Box",
        view="plane",
        tier=7,
    ),
    Preset(
        "BALL_BOUNCES_ON_THE_MOON",
        "The same bounce on the Moon",
        "The ball of the bounce at e = 0.5, dropped from 1 m on the Moon: the same heights, "
        "1, 0.25, 0.0625 m, and every flight 2.46 times as long as on the Earth.",
        ball_bounces_on_the_moon,
        focus="Ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "BEAN_BAG",
        "A bean bag lands and skates",
        "A bag thrown level at 2 m/s with e = 0 lands and stays down; with no friction it "
        "skates on at 2 m/s along the floor, where a real bag would stop.",
        bean_bag,
        focus="Bean bag",
        view="plane",
        tier=7,
    ),
    Preset(
        "PUCKS_AT_THE_END_AND_THE_CENTRE",
        "A puck at the end, a puck at the centre",
        "Two pucks strike two rods of boxes alike, one 0.4 m from the centre and one at the "
        "centre: both boxes move off, and only the one struck at its end turns.",
        pucks_at_the_end_and_the_centre,
        focus="Struck at its end",
        view="plane",
        tier=7,
    ),
]
