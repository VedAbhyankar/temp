"""Tier 7's presets: shapes that touch, and the impulses at their contact points.

The spec's four acceptance scenarios: a ball bounces on a floor on the Earth, back to
its height at e = 1 and each time a quarter as high at e = 0.5; a box lands on its
corner and starts to turn; two discs meet off centre; three stacked boxes sink and
tilt, measured as Tier 8's trigger. Each build function calls the Scene's public
methods and nothing else, so its explainer can show the very same code.

The presets the language states are built from their programs, worlds/tier7/KEY.scene (language_spec.md 11.4); the others
still have a build function, each waiting on a mechanism of the compiler (docs/lab/language_cutover.md).
"""

from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.vector import Vector2
from mathematics.quantity import sqrt
from mathematics.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from physics.rotation import shapes
from simulation.datasets.collisions import COLLISIONS
from simulation.presets.evidence import imbalance, parting_ratio
from simulation.datasets.bounces import BOUNCES, basketball, is_basketball, tennis
from simulation.datasets.galileo import GALILEO
from simulation.presets.bounce_drag import drag_terms, rebound_range
from simulation.presets.preset import Preset
from simulation.presets.programs import from_programs
from simulation.presets.tier5_surface import surface_pull_range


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

_PYTHON_PRESETS = [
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

_PRESETS = {
    preset.key: preset
    for preset in _PYTHON_PRESETS
    + from_programs(
        7,
        (
        "BALL_BOUNCES_BACK",
        "BALL_BOUNCES_LOWER",
        "BALL_BOUNCES_ON_THE_MOON",
        "BOX_LANDS_ON_A_CORNER",
        "DISCS_MEET_OFF_CENTRE",
        "THREE_BOX_STACK",
        "NEWTONS_CRADLE",
        "SUPERBALL_IN_A_BOX",
        "BLOCK_ON_A_FRICTIONLESS_SLOPE",
        "BALL_OFF_A_WALL",
        "ROD_STRUCK_OFF_CENTRE",
        "CORNER_SENDS_IT_BACK",
        ),
    )
}

TIER7_PRESETS = [
    _PRESETS[key]
    for key in (
        "BALL_BOUNCES_BACK",
        "BALL_BOUNCES_LOWER",
        "BOX_LANDS_ON_A_CORNER",
        "DISCS_MEET_OFF_CENTRE",
        "THREE_BOX_STACK",
        "NEWTONS_CRADLE",
        "SUPERBALL_IN_A_BOX",
        "DOMINOES_ON_ICE",
        "BALL_BOUNCES_ON_THE_MOON",
        "BLOCK_ON_A_FRICTIONLESS_SLOPE",
        "BALL_OFF_A_WALL",
        "ROD_STRUCK_OFF_CENTRE",
        "CORNER_SENDS_IT_BACK",
        "NEWTONS_PENDULUMS",
        "THREE_RESTITUTIONS",
    )
]
