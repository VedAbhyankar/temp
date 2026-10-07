"""The Moon's pull at its surface, measured: Apollo 17's traverse gravimeter.

A gravimeter carried on the lunar rover read the change of gravity from station to station
across the Taurus-Littrow valley, and its reading at the lunar module's site, tied to a known
value on the Earth, gave the pull there: 162 694.6 milligals, "an uncertainty of +-5 mgal is
ascribed to this measurement". The report does not say what kind of uncertainty that is; it is
read as a standard uncertainty (A0.40). A second value, 162 701.5 mgal, came after the third
moonwalk from a reading on a shifted bias; the authors adopt the first. A milligal is 10^-5
m/s^2. Figures are copied as printed, in the printed units, and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Dimension, Quantity, decimal
from simulation.data import Dataset, Measurement, Source, measured, stated

TALWANI_1973 = Source(
    "M. Talwani, G. Thompson, B. Dent, H.-G. Kahle and S. Buck, 'Traverse Gravimeter "
    "Experiment', chapter 13 of the Apollo 17 Preliminary Science Report, NASA SP-330 (1973)",
    where="Summary and conclusions: 'the value of gravity at the Taurus-Littrow landing site is "
    "162 694.6 + 5 mgal'; Discussion: 'the initial determination of 162 694.6 mgal has been "
    "adopted. An uncertainty of +-5 mgal is ascribed to this measurement'; 'a second value of "
    "g = 162 701.5 mgal was determined after EVA-3'",
    url="https://an.rsl.wustl.edu/apollo/data/a17/station0/tge/docs/tge_psr.pdf",
)

ACCELERATION = Dimension(length=1, time=-2)
MILLIGAL = Quantity(1e-5, ACCELERATION, radius=2e-21)  # 1 Gal = 1 cm/s^2, so 10^-5 m/s^2


def _pull(label, value, spread, note):
    """A pull printed in milligals as metres per second squared, its uncertainty a standard
    one where the report gives it, a statement where it gives none."""
    if spread is None:
        reading = stated(label, value, DIMENSIONLESS, TALWANI_1973, note)
        return Measurement(label, reading.value * MILLIGAL, None, TALWANI_1973, note, "unknown")
    reading = measured(label, value, spread, DIMENSIONLESS, TALWANI_1973, note=note)
    return Measurement(
        label, reading.value * MILLIGAL, reading.sigma * MILLIGAL, TALWANI_1973, note, "stated"
    )


LUNAR_GRAVITY = Dataset(
    "LUNAR_GRAVITY",
    "The Moon's pull at the Apollo 17 landing site, from the traverse gravimeter",
    TALWANI_1973,
    [
        _pull(
            "Apollo 17 gravimeter, the pull at the lunar module's site",
            "162694.6",
            "5",
            "The adopted value, tied to a known gravity on the Earth; its uncertainty is "
            "ascribed by the authors, its kind unstated.",
        ),
        _pull(
            "Apollo 17 gravimeter, the second value after the third moonwalk",
            "162701.5",
            None,
            "From a reading on a bias shifted by about 5 mgal; the authors do not adopt it.",
        ),
    ],
    note="The site is the Taurus-Littrow valley, a basin of mare basalt between massifs; the "
    "pull there holds that mass as well as the Moon's sphere.",
)
