"""Pendulums and a falling slinky, measured: Tier 10's turning planet and its finite delay.

A driven Foucault pendulum at 26.9208 degrees south, four runs of four days each, its
plane's turning read by a magnetic sensor; and two real slinkies dropped from rest and
filmed at 300 frames a second, their bottoms still until the collapse front arrives.
Figures are copied as printed, in the printed units, and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from simulation.data import Dataset, Measurement, Source, measured, stated

RADIAN_PER_SECOND = Dimension(time=-1)
DEGREE_PER_HOUR = PI / 648000.0 * Quantity(1.0, RADIAN_PER_SECOND)  # pi / 180 / 3600 rad/s
GRAM = Quantity(1e-3, Dimension(mass=1))

SCATENA_2026 = Source(
    "E. Scatena and V. A. Cammarosano, 'A short driven Foucault pendulum at 26.9 deg S "
    "latitude', Revista Brasileira de Ensino de Fisica 48, e20260135 (2026), "
    "doi 10.1590/1806-9126-RBEF-2026-0135",
    where="Table 5, 'Summary of results': each run's global mean and its error, the standard "
    "deviation between turns over the square root of their number (section 4.3, Fig. 17); "
    "the latitude, 26.9208 deg S at Blumenau, and the pendulum, 2.4 m with a 7 kg bob, from "
    "sections 1 and 3",
    url="https://www.scielo.br/j/rbef/a/hsv8dhmVLGM85JyyM8W3H9k/?lang=en",
)
CROSS_WHEATLAND_2012 = Source(
    "R. C. Cross and M. S. Wheatland, 'Modeling a falling slinky', American Journal of "
    "Physics 80, 1051 (2012), arXiv 1208.4629",
    where="Table I (each slinky's mass), Table II (the total collapse time of the best fit, "
    "set largely by the collapse time read from the film, section IV C), Table III (the "
    "observed fundamental period); the frame interval, 0.01 s, taken by the authors as the "
    "collapse time's uncertainty (section IV C, Eq. 40)",
    url="https://arxiv.org/abs/1208.4629",
)


def _turning(label, rate, error, run):
    """A run's turning rate as printed in degrees an hour, its error a standard uncertainty."""
    value = decimal(rate, DIMENSIONLESS) * DEGREE_PER_HOUR
    sigma = decimal(error, DIMENSIONLESS) * DEGREE_PER_HOUR
    note = f"Run {run}: a driven pendulum, its plane turning anticlockwise seen from above."
    return Measurement(label, value, sigma, SCATENA_2026, note, "stated")


PENDULUMS = Dataset(
    "PENDULUMS",
    "A Foucault pendulum's turning at 26.9 deg S, and a falling slinky's collapse",
    SCATENA_2026,
    [
        _turning("Blumenau, run 1", "6.8", "0.3", 1),
        _turning("Blumenau, run 2", "6.8", "0.3", 2),
        _turning("Blumenau, run 3", "7.0", "0.3", 3),
        _turning("Blumenau, run 4", "7.1", "0.3", 4),
        stated(
            "Blumenau's latitude, deg south",
            "26.9208",
            DIMENSIONLESS,
            SCATENA_2026,
            note="An input: the place the runs were made, as printed.",
        ),
        measured(
            "Slinky B's collapse time",
            "0.27",
            "0.01",
            SECOND,
            CROSS_WHEATLAND_2012,
            note="The plastic slinky, no turns collapsed when hanging (xi_1 = 1).",
        ),
        measured(
            "Slinky A's collapse time",
            "0.27",
            "0.01",
            SECOND,
            CROSS_WHEATLAND_2012,
            note="The metal slinky, 9.5 of its 86 turns collapsed when hanging.",
        ),
        Measurement(
            "Slinky B's mass",
            decimal("48.7", DIMENSIONLESS) * GRAM,
            None,
            CROSS_WHEATLAND_2012,
            "An input, precision as printed.",
            "unknown",
        ),
        stated(
            "Slinky B's observed fundamental period",
            "1.77",
            SECOND,
            CROSS_WHEATLAND_2012,
            note="An input, precision as printed: k = 16 m / T0^2 for an ideal slinky (Eq. 38).",
        ),
    ],
    note="Scatena and Cammarosano's errors are standard errors of each run's mean; Cross and "
    "Wheatland take one frame interval, 0.01 s, as the collapse time's standard uncertainty.",
)
