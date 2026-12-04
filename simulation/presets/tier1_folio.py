"""Galileo's folio 116v: balls off a table under the planet's pull, sliding and rolling (Pass 1, P4, redone).

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and recorded where it landed from a table 828
punti high (simulation/datasets/galileo.py). The ball rolled.

It is built from its program, worlds/tier1/GALILEOS_FOLIO_116V_FLIGHTS.scene (Tier 1 is cut over: language_spec.md
11.4); its evidence stays a Python function found by the key (evidence_kept.py): each row's model error is built at the
run from the difference of two landings, and the rolling factor is the ball's, Tier 6's Ball.inertia.

Proof: tier1.md, "Methods and proofs", `tier1_folio.py`, the module."""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    decimal,
    sqrt,
)
from mathematics.units_dynamics import KILOGRAM
from physics.rotation.shapes import Ball
from simulation.data import ModelError
from simulation.datasets.galileo import DISTANCES_116V, FOLIO_116V_LANDINGS, HEIGHTS_116V, PUNTO, TABLE_116V
from simulation.presets.programs import from_programs

BALL_MASS = decimal("1", KILOGRAM)  # a body with a mass, so the planet's pull acts on it (the program's `mass 1.0 kg`)
BALL_RADIUS = decimal("0.01", METRE)  # chosen: it cancels from the rolling factor k
BALL = Ball(BALL_RADIUS)  # Tier 6's solid ball: its inertia is 2/5 m r²


def rolling_factor():
    """k = I/(m r²) of the ball, from Tier 6's Ball.inertia: 2/5 for a solid sphere (the derivation above)."""
    return BALL.inertia(BALL_MASS) / (BALL_MASS * BALL_RADIUS * BALL_RADIUS)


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
        # A0.40, item 72: the model error is a standard uncertainty, combined in quadrature with the
        # measured sigma by compare; the prediction's range stays the law's own
        model = ModelError(omitted, "first omitted term",
                           "the rotation the law omits: the difference of the sliding and rolling landings")
        rows.append((f"Slides from {text} punti: d = sqrt(4 h H), its model error the rotation omitted",
                     sliding, landing, model))
    for text, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
        rows.append((f"Rolls from {text} punti: d = sqrt(4 h H / (1 + k)), its limits the groove and slipping",
                     _landing(text, True), landing))
    return rows


def ground_marks():
    """Galileo's recorded landing distances, drawn on the floor by the view: [(x in metres, label)], the folio's
    distances in punti (least count one punto) times the punto's size (Drake 1990, p. 10), each labelled with it."""
    metres = PUNTO.value
    return [(float(metres) * float(distance), f"Galileo {distance} punti")
            for height, distance in zip(HEIGHTS_116V, DISTANCES_116V)]


TIER1_FOLIO_PRESETS = from_programs(1, ("GALILEOS_FOLIO_116V_FLIGHTS",))

__all__ = ["TIER1_FOLIO_PRESETS"]
