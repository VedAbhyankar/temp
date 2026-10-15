"""Galileo's folio 116v: balls off a table under the planet's pull, sliding and rolling (Pass 1, P4).

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and recorded where it landed from a table 828
punti high (simulation/datasets/galileo.py). The ball rolled. Here five balls are launched with the speed a sliding
ball gives, v = √(2 g h), and five with the speed a rolling sphere gives, v = √(10 g h / 7), from the table's edge at
the height H above the Earth's surface, under the Earth's real pull (scene.set_planet). Each landing at
d = v t = √(4 h H) (sliding) or √(20 h H / 7) (rolling), in punti, holds no g and no punto. The sliding law is the
idealisation the preset states; Galileo's ball rolled, so the sliding landings disagree with his distances, and the
rolling landings are the ones that agree. The rolling speed is derived in Tier 6 (rotation) and Tier 8 (rolling
without slipping); Tier 1 takes it as stated.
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
from simulation.datasets.galileo import FOLIO_116V_LANDINGS, HEIGHTS_116V, PUNTO, TABLE_116V
from simulation.presets.preset import Preset

BALL_MASS = decimal("1", KILOGRAM)  # a body with a mass, so the planet's pull acts on it
SPACING = decimal("0.1", METRE)  # the balls start 0.1 m apart along the table, so their pulls are defined
FLIGHTS = [(text, False) for text in HEIGHTS_116V] + [(text, True) for text in HEIGHTS_116V]


def galileos_flights(scene):
    """Ten balls leave the table's edge, five sliding and five rolling, and fall to the ground under Earth's pull."""
    scene.set_axes(2)
    scene.set_planet("earth")
    scene.set_step_size(decimal("0.0005", SECOND))
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the pull at the surface, where y = 0
    table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
    for k, (text, rolls) in enumerate(FLIGHTS):
        drop = decimal(text, DIMENSIONLESS) * PUNTO
        # v² = 10 g h / 7 for a rolling sphere (Tier 6 and 8); v² = 2 g h for a sliding body
        share = decimal("10", DIMENSIONLESS) / 7 if rolls else decimal("2", DIMENSIONLESS)
        speed = sqrt(share * g * drop)
        label = f"{'Rolls' if rolls else 'Slides'} from {text}"
        ball = scene.add_body(
            label,
            Vector2(SPACING * float(k), table),
            Vector2(speed, 0.0 * METRE_PER_SECOND),
            BALL_MASS,
        )
        scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("0.45", SECOND))


def _landing(text, rolls):
    """The landing from the table's foot, in punti: d = √(4 h H) sliding, √(20 h H / 7) rolling."""
    h = decimal(text, DIMENSIONLESS)
    top = decimal(TABLE_116V, DIMENSIONLESS)
    share = decimal("20", DIMENSIONLESS) / 7 if rolls else decimal("4", DIMENSIONLESS)
    return sqrt(share * h * top)


def _flight_evidence(scene):
    """Each landing beside Galileo's distance from the same height, sigma from the record's scatter."""
    rows = []
    for rolls in (False, True):
        for text, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
            if rolls:
                theory = f"Rolls from {text} punti: d = sqrt(20 h H / 7), the rolling ball"
            else:
                theory = (f"Slides from {text} punti: d = sqrt(4 h H), the idealisation; "
                          "the ball rolled, see the rolling row")
            rows.append((theory, _landing(text, rolls), landing))
    return rows


TIER1_FOLIO_PRESETS = [
    Preset(
        "GALILEOS_FOLIO_116V_FLIGHTS",
        "Galileo's folio 116v: balls off the table, sliding and rolling",
        "Galileo's balls from 300 to 1000 punti, off a table 828 punti high under Earth's pull: the sliding "
        "law lands them far beyond his distances, and the rolling law, which his ball obeyed, agrees.",
        galileos_flights,
        focus=f"Rolls from {HEIGHTS_116V[0]}",
        view="plane",
        tier=1,
        evidence=_flight_evidence,
        shows=("velocity",),
    )
]

__all__ = ["TIER1_FOLIO_PRESETS"]
