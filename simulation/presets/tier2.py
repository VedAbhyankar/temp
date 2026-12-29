"""Tier 2's presets: scenes of bodies with a mass, moved by forces, for every kind of question Newton's three laws
answer with a known, external force.

Each is built from its program, worlds/tier2/KEY.scene (Tier 2 is cut over: language_spec.md 11.4), whose calls are the
Scene's public methods; the explainer's "Build it yourself" code makes the same calls in Python. The functions below
are the evidence of three presets that the programs' `evidence` lines cannot state (simulation.presets.evidence_kept).
"""

from mathematics.core.quantity import DIMENSIONLESS, Quantity, decimal
from physics.gravitation.units import MOON_RADIUS
from simulation.datasets.falling import FALLING
from simulation.datasets.moon_gravity import FREE_AIR_GRADIENT, LUNAR_GRAVITY
from simulation.presets.evidence import named
from simulation.presets.programs import from_programs

# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------

TWO = decimal("2", DIMENSIONLESS)
# A float's relative rounding, twice over: a ratio W / (m g) worked in floats from the
# engine's own product W = m g lies within this of 1 (A0.8).
ROUNDING = 4.5e-16


def _weight_per_mass(scene, obj):
    """A body's weight over its mass and the pull at its place, |W| / (m |g|): the share of
    its matter gravity acts on (A2.14). Worked from the nominal figures, the measured G M
    cancelling from it, its range the floats' rounding."""
    weight = scene.weight(obj.id).magnitude().value
    pull = scene.gravity_on(obj.id).magnitude().value
    return weight / (obj.mass.value * pull)


def eotvos(first, second):
    """The Eotvos ratio of two accelerations at one place, 2 |a1 - a2| / |a1 + a2|."""
    return TWO * abs(first - second) / (first + second)


def _falling_evidence(scene):
    """Newton's weight in proportion to mass, and Aristotle's speed in proportion to weight,
    beside Newton's pendulums and MICROSCOPE."""
    marble, ball = named(scene, "10 g marble"), named(scene, "10 kg ball")
    ratios = [_weight_per_mass(scene, body) for body in (marble, ball)]
    newton = Quantity(2 * abs(ratios[0] - ratios[1]) / (ratios[0] + ratios[1]), DIMENSIONLESS,
                      radius=2 * ROUNDING)  # fmt: skip
    platinum, titanium = (
        FALLING["MICROSCOPE's platinum mass"],
        FALLING["MICROSCOPE's titanium mass"],
    )
    pendulums, microscope = FALLING["Newton's pendulums, eta"], FALLING["MICROSCOPE, eta(Ti, Pt)"]
    equal = decimal("0", DIMENSIONLESS)  # equal weights: Aristotle's speeds are equal
    aristotle = "Aristotle, read as a fall in proportion to weight"
    return [
        ("Newton, weight in proportion to mass", newton, pendulums),
        (aristotle + ", equal weights", equal, pendulums),
        ("Newton, weight in proportion to mass", newton, microscope),
        (aristotle, eotvos(platinum.value, titanium.value), microscope),
    ]


# The scene's pull is that of a sphere of the Moon's mean radius. The gravimeter stood in the
# Taurus-Littrow valley, 2.6 km below that sphere, where the pull is greater. The report's own
# free-air gradient, 0.19 mgal/m, carries the pull down to the site's radius; the radius is the
# lunar module's, read in Haase and others (2019, Table 3) from a terrain model tied to laser
# altimetry (docs/project/sources: the paper, section 2.1.1).
SITE_RADIUS = LUNAR_GRAVITY["Apollo 17 lunar module site, the distance from the Moon's centre of mass"]


def moon_pull_range(scene):
    """The Moon's pull at the Apollo 17 site as the sphere of the scene gives it: the pull at
    the mean radius, carried down by the report's free-air gradient over the depth of the site
    below the mean sphere. The range holds the radius's 3 sigma, the gradient's rounding
    (0.19 is the value of 2 g / r to two digits), the gradient's own curvature (the terms of
    g (1 - x)^-2 beyond 1 + 2 x, g x^2 (3 - 2 x) / (1 - x)^2 for x the depth over the radius,
    each positive) and the turning left out (A5.27, decisions 9). It holds no mass anomaly
    and no flattening: the sphere has none (A5.27)."""
    drop = named(scene, "Dropped crate")
    pull = scene.gravity_on(drop.id).magnitude()
    depth = MOON_RADIUS - SITE_RADIUS.range
    carried = pull + FREE_AIR_GRADIENT * depth
    share = depth.upper / MOON_RADIUS.lower
    curvature = pull.upper * share * share * (3 - 2 * share) / ((1 - share) * (1 - share))
    reach = curvature + scene.turning_left_out(drop.id).upper
    return carried.widened_by(Quantity(reach, pull.dimension))


def _moon_evidence(scene):
    """The Moon's pull from its mass and radius, beside Apollo 17's gravimeter."""
    theory = "Newton's law, the Moon's G M and mean radius, carried to the site by the free-air gradient"
    return [
        (
            theory,
            moon_pull_range(scene),
            LUNAR_GRAVITY["Apollo 17 gravimeter, the pull at the lunar module's site"],
        )
    ]


TIER2_PRESETS = from_programs(
    2,
    (
        "CART_AND_CAR",
        "BLOCK_PUSHED",
        "MASSES_FALL_TOGETHER",
        "CANNON_PUSH",
        "FIRST_LAW",
        "FORCES_ADD",
        "TUG_OF_WAR",
        "SKATERS_PUSH_APART",
        "SKATERS_WITHOUT_THE_THIRD_LAW",
        "PAIR_PUSHES_ITSELF",
        "APPLE_IN_A_FALLING_ELEVATOR",
        "PULLED_TOGETHER",
        "CRATE_ON_THE_MOON",
        "MASSES_ON_ONE_PATH",
        "WIND_ON_LIGHT_AND_HEAVY",
        "CROSSWIND_KICK",
        "MODEL_ROCKET",
        "DOCKING",
        "HOVER",
    ),
)
