"""Galileo's folio 116v: balls off a table under the planet's pull, sliding and rolling (Pass 1, P4, redone).

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and recorded where it landed from a table 828
punti high (simulation/datasets/galileo.py). The ball rolled.

Energy at the table's edge. A ball of mass m and radius r falls a height h, and at the edge it has translational speed
v and angular speed ω. Without slipping ω = v/r, and energy is kept: m g h = ½ m v² + ½ I ω² = ½ m v² (1 + I/(m r²)).
So v² = 2 g h / (1 + k) with k = I/(m r²). A sliding body has no rotation: k = 0 and v² = 2 g h. The moment of inertia
is Tier 6's `Ball.inertia`, I = (2/5) m r² for a solid sphere, so k = 2/5 and v² = (10/7) g h. The mass and the radius
cancel from k; the ball's radius is chosen and does not enter the speed.

Landings. Leaving the edge horizontally, every ball falls H in t = √(2H/g), so d = v t and d² = 4 h H/(1 + k): the
sliding landing √(4 h H) and the rolling landing √(20 h H / 7), in punti, with g and the punto cancelled.

The comparison. The sliding law omits the rotation: its first omitted term is the rotational share of the energy, and
its model error is the difference between the two landings. The sliding row carries that difference as its model error
(DATA.md, item 72); the rolling row carries none, and names its idealisations, the groove and the ball's slipping, as its
limits. The verdicts are the comparison's (readings.evidence), in standard deviations; none is written here.

The earth's pull is `scene.set_planet("earth")`, with g = GM/R² from engine/tier5_gravitation/units.py.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier6_rotation.shapes import Ball
from simulation.datasets.galileo import FOLIO_116V_LANDINGS, HEIGHTS_116V, PUNTO, TABLE_116V
from simulation.presets.preset import Preset

BALL_MASS = decimal("1", KILOGRAM)  # a body with a mass, so the planet's pull acts on it
BALL_RADIUS = decimal("0.01", METRE)  # chosen: it cancels from the rolling factor k
BALL = Ball(BALL_RADIUS)  # Tier 6's solid ball: its inertia is 2/5 m r²
SPACING = decimal("0.1", METRE)  # the balls start 0.1 m apart along the table, so their pulls are defined
FLIGHTS = [(text, False) for text in HEIGHTS_116V] + [(text, True) for text in HEIGHTS_116V]


def rolling_factor():
    """k = I/(m r²) of the ball, from Tier 6's Ball.inertia: 2/5 for a solid sphere (the derivation above)."""
    return BALL.inertia(BALL_MASS) / (BALL_MASS * BALL_RADIUS * BALL_RADIUS)


def galileos_flights(scene):
    """Ten balls leave the table's edge, five sliding and five rolling, and fall to the ground under Earth's pull."""
    scene.set_axes(2)
    scene.set_planet("earth")
    scene.set_step_size(decimal("0.0005", SECOND))
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the pull at the surface, where y = 0
    table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
    k = rolling_factor()
    for index, (text, rolls) in enumerate(FLIGHTS):
        drop = decimal(text, DIMENSIONLESS) * PUNTO
        share = decimal("2", DIMENSIONLESS) / (1.0 + k) if rolls else decimal("2", DIMENSIONLESS)
        speed = sqrt(share * g * drop)  # v² = 2 g h / (1 + k), from energy and v = ω r
        label = f"{'Rolls' if rolls else 'Slides'} from {text}"
        ball = scene.add_body(
            label,
            Vector2(SPACING * float(index), table),
            Vector2(speed, 0.0 * METRE_PER_SECOND),
            BALL_MASS,
        )
        scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("0.45", SECOND))


def _landing(text, rolls):
    """The landing from the table's foot, in punti: d = √(4 h H/(1 + k)), g and the punto cancelled."""
    h = decimal(text, DIMENSIONLESS)
    top = decimal(TABLE_116V, DIMENSIONLESS)
    four = decimal("4", DIMENSIONLESS)
    share = four / (1.0 + rolling_factor()) if rolls else four
    return sqrt(share * h * top)


def _flight_evidence(scene):
    """Each landing beside Galileo's distance from the same height. The sliding row carries the rotation the law
    omits as its model error (the difference of the two landings); the rolling row carries none."""
    rows = []
    for text, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
        sliding, rolling = _landing(text, False), _landing(text, True)
        omitted = abs(sliding - rolling)  # the first omitted term: the rotational share of the energy
        rows.append((f"Slides from {text} punti: d = sqrt(4 h H), its model error the rotation omitted",
                     sliding.widened_by(omitted), landing))
    for text, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
        rows.append((f"Rolls from {text} punti: d = sqrt(4 h H / (1 + k)), its limits the groove and slipping",
                     _landing(text, True), landing))
    return rows


TIER1_FOLIO_PRESETS = [
    Preset(
        "GALILEOS_FOLIO_116V_FLIGHTS",
        "Galileo's folio 116v: balls off the table, sliding and rolling",
        "Galileo's balls from 300 to 1000 punti, off a table 828 punti high under Earth's pull: the sliding "
        "law omits the rotation, and the rolling law, which his ball obeyed, is the comparison's.",
        galileos_flights,
        focus=f"Rolls from {HEIGHTS_116V[0]}",
        view="plane",
        tier=1,
        evidence=_flight_evidence,
        shows=("velocity",),
    )
]

__all__ = ["TIER1_FOLIO_PRESETS"]
