"""Tier 1's folio 116v: five balls sliding off a table, the coupled effect shown failing (Pass 1, P4).

Galileo's folio 116v (simulation/datasets/galileo.py) releases a ball from five heights, 300 to 1000 punti, and
records where it lands from a table 828 punti high. Here five balls leave the table's edge horizontally at the speed
a sliding fall gives, v = √(2 g h), and fall under the constant field of Tier 1, labelled as such. The landing is then
d = √(4 h H) in punti, with g and the punto's length cancelling; Galileo's distances disagree with it, and the rolling
ball of Tier 8 is the repair.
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
from simulation.datasets.galileo import FOLIO_116V_LANDINGS, HEIGHTS_116V, PUNTO, TABLE_116V
from simulation.presets.preset import Preset

STANDARD_G = decimal("9.80665", METRE_PER_SECOND_SQUARED)  # the standard value, exact by definition (1901)


def galileos_flights(scene):
    """Five balls leave the table's edge at √(2 g h) and fall: the sliding law, in the constant field."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
    for text in HEIGHTS_116V:
        drop = decimal(text, DIMENSIONLESS) * PUNTO
        speed = sqrt(decimal("2", DIMENSIONLESS) * STANDARD_G * drop)
        ball = scene.add_object(
            f"Slides from {text}",
            x=Vector2(0.0 * METRE, table),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -STANDARD_G),
        )
        scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("0.45", SECOND))


def _sliding_landing(text):
    """The sliding law's landing from the table's foot, in punti: d = √(4 h H), g and the punto cancelled."""
    h = decimal(text, DIMENSIONLESS)
    top = decimal(TABLE_116V, DIMENSIONLESS)
    return sqrt(decimal("4", DIMENSIONLESS) * h * top)


def _flight_evidence(scene):
    """Each sliding landing beside Galileo's distance from the same height (its sigma from the record)."""
    return [
        (f"Slides from {text} punti: d = sqrt(4 h H)", _sliding_landing(text), landing)
        for text, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS)
    ]


TIER1_FOLIO_PRESETS = [
    Preset(
        "GALILEOS_FOLIO_116V_FLIGHTS",
        "Galileo's folio 116v: five balls sliding off the table",
        "Galileo's balls from 300 to 1000 punti, sliding off a table 828 punti high at √(2gh): each lands far "
        "short of his distance: the sliding law is what fails.",
        galileos_flights,
        focus=f"Slides from {HEIGHTS_116V[0]}",
        view="plane",
        tier=1,
        evidence=_flight_evidence,
        shows=("velocity",),
    )
]

__all__ = ["TIER1_FOLIO_PRESETS"]
