"""Tier 7's presets: shapes that touch, and the impulses at their contact points.

The spec's four acceptance scenarios: a ball bounces on a floor on the Earth, back to
its height at e = 1 and each time a quarter as high at e = 0.5; a box lands on its
corner and starts to turn; two discs meet off centre; three stacked boxes sink and
tilt, measured as Tier 8's trigger. Each build function calls the Scene's public
methods and nothing else, so its explainer can show the very same code.
"""

from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics import angles
from mathematics.vector import Vector2
from mathematics.quantity import sqrt
from mathematics.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from physics.rotation import shapes
from mathematics.units_rotation import RADIAN_PER_SECOND
from simulation.datasets.collisions import COLLISIONS
from simulation.presets.evidence import imbalance, parting_ratio
from simulation.datasets.bounces import BOUNCES, basketball, is_basketball, tennis
from simulation.datasets.galileo import GALILEO
from simulation.presets.bounce_drag import drag_terms, rebound_range
from simulation.presets.preset import Preset
from simulation.presets.tier5_surface import surface_pull_range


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


def dominoes_on_ice(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.add_static_body(
        "Ice",
        x=Vector2(decimal("1", METRE), decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    dominoes = []
    for k, x in enumerate(("0", "0.1", "0.2", "0.3")):
        domino = scene.add_rigid_body(
            f"Domino {k + 1}",
            x=Vector2(decimal(x, METRE), decimal("0.15", METRE)),
            v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("0.1", KILOGRAM),
            shape=shapes.Box(decimal("0.05", METRE), decimal("0.3", METRE)),
        )
        if dominoes:
            scene.set_pair_restitution(dominoes[-1].id, domino.id, decimal("1", DIMENSIONLESS))
        dominoes.append(domino)
    scene.stop_at_time(decimal("0.4", SECOND))


def block_on_a_frictionless_slope(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal("30", DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the slope's outward normal
    scene.add_static_body(
        "Slope",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
        orientation=tilt,
    )
    scene.add_rigid_body(
        "Block",
        x=decimal("0.55", METRE) * across,
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
        orientation=tilt,
    )
    scene.stop_at_time(decimal("0.2", SECOND))


def ball_off_a_wall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    wall = scene.add_static_body(
        "Wall",
        x=Vector2(decimal("1.25", METRE), 0.0 * METRE),
        shape=shapes.Box(decimal("0.5", METRE), decimal("4", METRE)),
    )
    scene.add_rigid_body(
        "Elastic ball",
        x=Vector2(0.0 * METRE, decimal("0.6", METRE)),
        v=angles.polar(
            decimal("2", METRE_PER_SECOND), angles.degrees(decimal("30", DIMENSIONLESS))
        ),
        mass=decimal("0.2", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    soft = scene.add_rigid_body(
        "Soft ball",
        x=Vector2(0.0 * METRE, decimal("-0.6", METRE)),
        v=angles.polar(
            decimal("2", METRE_PER_SECOND), angles.degrees(decimal("30", DIMENSIONLESS))
        ),
        mass=decimal("0.2", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.set_pair_restitution(soft.id, wall.id, decimal("0.5", DIMENSIONLESS))
    scene.stop_at_time(decimal("1", SECOND))


def rod_struck_off_centre(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    for name, y in (("Rod struck at its centre", "1"), ("Rod struck off centre", "-1")):
        scene.add_rigid_body(
            name,
            x=Vector2(0.0 * METRE, decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("0.05", METRE), decimal("1", METRE)),
        )
    for name, y in (("Puck at the centre", "1"), ("Puck off centre", "-0.55")):
        scene.add_rigid_body(
            name,
            x=Vector2(decimal("-0.375", METRE), decimal(y, METRE)),
            v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
    scene.stop_at_time(decimal("1", SECOND))


def corner_sends_it_back(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    scene.add_static_body(
        "Bottom wall",
        x=Vector2(decimal("-0.5", METRE), decimal("-0.25", METRE)),
        shape=shapes.Box(decimal("3.5", METRE), decimal("0.5", METRE)),
    )
    scene.add_static_body(
        "Right wall",
        x=Vector2(decimal("1.25", METRE), decimal("0.75", METRE)),
        shape=shapes.Box(decimal("0.5", METRE), decimal("2.5", METRE)),
    )
    scene.add_rigid_body(
        "Ball",
        x=Vector2(decimal("-1", METRE), decimal("1", METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), decimal("-1", METRE_PER_SECOND)),
        mass=decimal("0.2", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    scene.stop_at_time(decimal("1.6", SECOND))


def newtons_pendulums(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    length = decimal("10", DIMENSIONLESS) * decimal("0.3048", METRE)  # ten feet
    chord = decimal("8", DIMENSIONLESS) * decimal("0.3048", METRE)  # A's descent, 8 feet
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    speed = chord * sqrt(g / length)  # v = c sqrt(g / L), at the lowest point
    for row, e, y in (("Wool", ("5", "9"), "0.3"), ("Glass", ("15", "16"), "0"),
                      ("Hard", ("1", "1"), "-0.3")):  # fmt: skip
        a = scene.add_rigid_body(
            f"{row} A",
            x=Vector2(decimal("-0.101", METRE), decimal(y, METRE)),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
        b = scene.add_rigid_body(
            f"{row} B",
            x=Vector2(0.0 * METRE, decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
        ratio = decimal(e[0], DIMENSIONLESS) / decimal(e[1], DIMENSIONLESS)
        scene.set_pair_restitution(a.id, b.id, ratio)
    scene.stop_at_time(decimal("0.01", SECOND))


def three_restitutions(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    for row, e, y in (("Elastic", "1", "0.3"), ("Inelastic", "0.5", "0"),
                      ("Perfectly inelastic", "0", "-0.3")):  # fmt: skip
        a = scene.add_rigid_body(
            f"{row} A",
            x=Vector2(decimal("-0.102", METRE), decimal(y, METRE)),
            v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
        b = scene.add_rigid_body(
            f"{row} B",
            x=Vector2(0.0 * METRE, decimal(y, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("2", KILOGRAM),
            shape=shapes.Disc(decimal("0.05", METRE)),
        )
        scene.set_pair_restitution(a.id, b.id, decimal(e, DIMENSIONLESS))
    scene.stop_at_time(decimal("0.0015", SECOND))


def newtons_pendulums_evidence(scene):
    """Each pair's changes of motion beside Newton's 3 inches in 8 feet, and the wool and glass
    pairs' parting ratios beside his 'about 5 to 9' and 'about 15 to 16' (A0.40)."""
    bound = COLLISIONS["Newton's pendulums, the changes of motion unequal by"]
    rows = []
    for row in ("Wool", "Glass", "Hard"):
        found = imbalance(scene, f"{row} A", f"{row} B")
        if found is not None:
            rows.append((f"Newton's third law at a contact, {row.lower()}", found, bound))
    for row, label in (("Wool", "Wool, restitution"), ("Glass", "Glass, restitution")):
        ratio = parting_ratio(scene, f"{row} A", f"{row} B")
        rows.append((f"The law of restitution, {row.lower()}", ratio, COLLISIONS[label]))
    return rows


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------


def _slope_evidence(scene):
    """Folio 107v: a ball let go on an inclined plane, its distances in equal times. A
    constant acceleration down the slope, g sin theta for a sliding block (a fixed share of
    it for a rolling ball), gives d = 1/2 a t^2, the power 2; a uniform speed gives 1."""
    power = GALILEO["Folio 107v, the power of the time"]
    return [
        ("Constant acceleration down the slope: d as t^2", decimal("2", DIMENSIONLESS), power),
        ("Uniform speed: d as t^1", decimal("1", DIMENSIONLESS), power),
    ]


def _bounce_evidence(*labels):
    """The scene's coefficient of restitution beside real balls dropped on a floor: each bounce
    keeps e of the speed and e^2 of the height, which a ball's own bounce reads as the square
    root of its rebound height over its release height (Allen and Allen, 2024). The balls fell
    through air from 2.05 m, so the epsilon they read lies below the e of a vacuum by up to the
    drag's bound (`bounce_drag`, decisions 9): the prediction is that range, from the bound up to
    e, and each ball's own limits give its bound."""

    def evidence(scene):
        e = scene.restitution
        pull = surface_pull_range()
        terms = {ball: drag_terms(ball, pull) for ball in ("basketball", "tennis")}
        rows = []
        for label in labels:
            ball = "basketball" if is_basketball(label) else "tennis"
            range_ = rebound_range(e, terms[ball])
            ball = ball if ball == "basketball" else "tennis ball"
            theory = (
                f"The scene's floor, e = {e.value:g}: each bounce keeps {e.value**2:g} of its "
                f"height; read from a drop through air, a {ball} reads {range_.lower:.4f} to "
                f"{range_.upper:.4f}"
            )
            rows.append((theory, range_, BOUNCES[label]))
        return rows

    return evidence


KEPT_EVIDENCE = {  # the evidence of the presets built from their programs, found by their key (evidence_kept.found_by)
    "BALL_BOUNCES_BACK": _bounce_evidence(basketball("27.7"), tennis("353")),
    "BALL_BOUNCES_LOWER": _bounce_evidence(basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")),
    "BALL_BOUNCES_ON_THE_MOON": _bounce_evidence(basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")),
    "BLOCK_ON_A_FRICTIONLESS_SLOPE": _slope_evidence,
}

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
        evidence=_bounce_evidence(basketball("27.7"), tennis("353")),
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
        evidence=_bounce_evidence(
            basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")
        ),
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
        "A superball with e = 1 thrown inside a box of four walls on the Earth bounces off "
        "floor, walls and ceiling, and its energy stays where it began.",
        superball_in_a_box,
        focus="Superball",
        view="plane",
        tier=7,
    ),
    Preset(
        "DOMINOES_ON_ICE",
        "Dominoes on ice skate",
        "A domino pushed at 1 m/s along frictionless ice strikes the next, and the row "
        "skates off together upright: with no friction to hold a domino's foot, nothing "
        "tips it over.",
        dominoes_on_ice,
        focus="Domino 4",
        view="plane",
        tier=7,
    ),
    Preset(
        "BALL_BOUNCES_ON_THE_MOON",
        "The same bounce on the Moon",
        "The ball of the bounce at e = 0.5, dropped from 1 m on the Moon: the same heights, "
        "and every flight 2.46 times as long as on the Earth.",
        ball_bounces_on_the_moon,
        focus="Ball",
        view="plane",
        tier=7,
        evidence=_bounce_evidence(
            basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")
        ),
    ),
    Preset(
        "BLOCK_ON_A_FRICTIONLESS_SLOPE",
        "A block slides off a frictionless slope",
        "A 1 kg block set at rest on a slope tilted 30° slides away at g sin 30° = 4.91 m/s²: "
        "a contact that only pushes along its normal cannot hold it. Tier 8's second trigger.",
        block_on_a_frictionless_slope,
        focus="Block",
        view="plane",
        tier=7,
        evidence=_slope_evidence,
    ),
    Preset(
        "BALL_OFF_A_WALL",
        "A ball off a wall",
        "Two 0.2 kg balls meet a wall at 2 m/s, 30° from its normal: the one with e = 1 "
        "leaves at 30°, the one with e = 0.5 at 49.1°, its speed across the wall halved and "
        "its speed along the wall kept.",
        ball_off_a_wall,
        focus="Soft ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "ROD_STRUCK_OFF_CENTRE",
        "A rod struck at its centre and off it",
        "Two 1 kg pucks at 1 m/s strike two 1 kg rods 1 m long: at the centre the puck stops "
        "and the rod slides at 1 m/s; 0.45 m off centre the rod slides at 0.452 m/s and turns "
        "at 2.44 rad/s, and the puck goes on at 0.548 m/s.",
        rod_struck_off_centre,
        focus="Rod struck off centre",
        view="plane",
        tier=7,
    ),
    Preset(
        "CORNER_SENDS_IT_BACK",
        "A corner sends a ball back",
        "A ball at (2, −1) m/s strikes the two walls of a right-angled corner and leaves at "
        "(−2, 1) m/s, 9 cm beside its own path: each wall reverses one component of the "
        "velocity.",
        corner_sends_it_back,
        focus="Ball",
        view="plane",
        tier=7,
    ),
    Preset(
        "NEWTONS_PENDULUMS",
        "Newton's ten-foot pendulums",
        "Newton's ten-foot pendulums meet at the bottom of the swing after a fall through a "
        "chord of 8 feet: balls of wool part at 5/9 of the speed they met with, glass at "
        "15/16, hard balls at all of it, and each pair's changes of motion are equal and "
        "opposite.",
        newtons_pendulums,
        focus="Wool B",
        view="plane",
        tier=7,
        evidence=newtons_pendulums_evidence,
    ),
    Preset(
        "THREE_RESTITUTIONS",
        "Elastic, inelastic, perfectly inelastic",
        "A 1 kg disc at 2 m/s strikes a 2 kg disc at rest three times over: at e = 1 it "
        "comes back at 2/3 m/s and no energy is lost; at e = 0.5 it stops and 1 J of its 2 J "
        "is lost; at e = 0 the two go on together at 2/3 m/s, and 4/3 J is lost, the most "
        "the momentum allows.",
        three_restitutions,
        focus="Inelastic B",
        view="plane",
        tier=7,
    ),
]
