"""The Moon's pull at its surface, measured: Apollo 17's traverse gravimeter.

A gravimeter carried on the lunar rover read the change of gravity from station to station
across the Taurus-Littrow valley, and its reading at the lunar module's site, tied to a known
value on the Earth, gave the pull there: 162 694.6 milligals, "an uncertainty of +-5 mgal is
ascribed to this measurement". The report does not say what kind of uncertainty that is; it is
read as a standard uncertainty (A0.40). A second value, 162 701.5 mgal, came after the third
moonwalk from a reading on a shifted bias; the authors adopt the first. A milligal is 10^-5
m/s^2. Figures are copied as printed, in the printed units, and converted in code.

The site's distance from the Moon's centre of mass is read in a second source, Haase and
others' map of the landing site (2019), which tied a terrain model of the valley to laser
altimetry; the report's own free-air gradient, 0.19 mgal/m, carries a pull from one radius to
another. Both stand beside the pull so that a prediction made on the Moon's mean sphere can be
carried to the site by the report's own gradient.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Dimension, Quantity, decimal, sqrt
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

HAASE_2019 = Source(
    "I. Haase, M. Wahlisch, P. Glaser, J. Oberst and M. S. Robinson, 'Coordinates and Maps of "
    "the Apollo 17 Landing Site', Earth and Space Science 6(1), 59-95 (2019), "
    "doi 10.1029/2018EA000408",
    where="Table 3, row LM: radius 1,734,773.9 m, in Mean-Earth/Polar-Axis coordinates, 'derived "
    "from the Narrow Angle Camera (NAC) digital terrain model and related to the Lunar Orbiter "
    "Laser Altimeter (LOLA) reference frame'; section 2.1.1: LOLA's radial accuracy of about "
    "1 m (Mazarico et al., 2013), and 'the standard deviation of the elevation differences of "
    "the 47 LOLA profiles and the corresponding elevations of the controlled NAC DTM was "
    "+-1.3 m'; elevations are given against 'the mean lunar radius of 1,737.4 km'",
    url="https://depositonce.tu-berlin.de/items/e0f7113f-a759-45b4-9a35-cb67526190ce",
)

ACCELERATION = Dimension(length=1, time=-2)
MILLIGAL = Quantity(1e-5, ACCELERATION, radius=2e-21)  # 1 Gal = 1 cm/s^2, so 10^-5 m/s^2


# The report's free-air gradient: "the free-air correction is 2 g_m / r, which yields a value of
# 0.19 mgal/m" (Talwani et al., Basic theory). It is the formula's value rounded to two digits,
# so the unrounded one lies within half a unit of the last digit either side: a rounding bound
# that holds the unrounded value for certain. 1 mgal = 10^-5 m/s^2, so 0.19 mgal/m = 1.9e-6 per second squared.
FREE_AIR_GRADIENT = Quantity(0.19 * 1e-5, Dimension(time=-2), radius=0.005 * 1e-5 + 1e-21)
FREE_AIR_GRADIENT_SOURCE = TALWANI_1973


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


def _site_radius():
    """The lunar module's distance from the Moon's centre of mass, 1,734,773.9 m. Its
    uncertainty is the quadrature of the two the paper gives, the altimeter's radial accuracy
    of about 1 m and the terrain model's scatter about the altimeter's profiles, 1.3 m; the
    kind of the first is unstated and is read as a standard one (A0.40)."""
    radius = decimal("1734773.9", Dimension(length=1))
    altimeter, terrain = decimal("1", Dimension(length=1)), decimal("1.3", Dimension(length=1))
    spread = sqrt(altimeter * altimeter + terrain * terrain)
    return Measurement(
        "Apollo 17 lunar module site, the distance from the Moon's centre of mass",
        radius, spread, HAASE_2019,
        "Radius in the altimeter's frame; the figure is the LM's, where the gravity tie was made "
        "(the traverse gravimeter's reference station); the sigma combines the paper's two figures.",
        "stated",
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
        _site_radius(),
    ],
    note="The site is the Taurus-Littrow valley, a basin of mare basalt between massifs; the "
    "pull there holds that mass as well as the Moon's sphere.",
)
