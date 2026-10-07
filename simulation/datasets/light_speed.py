"""The speed of light as it was measured, from Rømer's eclipses of Io to Evenson's laser,
and Weber and Kohlrausch's ratio of units from the bench: the data Tier 11c sets beside
Maxwell's 1/sqrt(mu0 eps0) (D11c.1 to D11c.5, D11c.7).

Each figure is copied as its source prints it, units and all, and converted in code. Hertz's
speed of electric waves (D11c.6) is printed by no primary source yet read, so it stays out,
listed in docs/sources/TO_READ.md. Conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    between,
    decimal,
)
from simulation.data import Dataset, Source, measured, stated
from simulation.datasets.induction import WEBER_KOHLRAUSCH

KILOMETRE_PER_SECOND = decimal("1000", METRE_PER_SECOND)
MINUTE = decimal("60", SECOND)

# The SI since 1983: the metre is the length light travels in 1/299 792 458 s, so c is exact.
C = decimal("299792458", METRE_PER_SECOND)
# The astronomical unit, exact by the IAU's resolution B2 of 2012.
ASTRONOMICAL_UNIT = decimal("149597870700", METRE)
# Air's index for visible light, 1.00025 to 1.00031 in a laboratory's dry air (the modified
# Edlén equation, D11d.9, from 400 to 700 nm, 0 to 30 °C, 95 to 105 kPa). The old measurements
# printed neither the air's state nor the light's colour, so the prediction in air spans the
# whole of it, and vacuum besides: n from 1 to 1.00032.
AIR_INDEX = between(decimal("1", DIMENSIONLESS), decimal("1.00032", DIMENSIONLESS))

ROEMER = Source(
    "O. Rømer, 'Démonstration touchant le mouvement de la lumière trouvé par M. Römer de "
    "l'Académie royale des sciences', Journal des sçavans, 7 December 1676, pp. 233-236",
    where="the announcement: the eclipse of Io of 9 November 1676 ten minutes late, and light "
    "about 22 minutes crossing the diameter of the Earth's orbit (the 22 minutes as summaries "
    "quote it; the article's own words to read)",
    url="https://www.persee.fr/collection/jds",
)
FIZEAU_1849 = Source(
    "H. Fizeau, 'Sur une expérience relative à la vitesse de propagation de la lumière', "
    "Comptes rendus de l'Académie des sciences 29, 90-92 (1849)",
    where="the toothed wheel of 720 teeth and the 8633 m from Suresnes to Montmartre; the "
    "speed 315 300 km/s as search summaries convert his figure in leagues (the leagues to read)",
    url="https://archive.org/details/comptesrendusheb29acad",
)
FOUCAULT_1862 = Source(
    "L. Foucault, 'Détermination expérimentale de la vitesse de la lumière', Comptes rendus de "
    "l'Académie des sciences 55, 501-503 and 792-796 (1862)",
    where="the rotating mirror: 298 000 km/s, 'thought to be accurate to about 500 km/s' as "
    "search summaries give it; whether the 500 is a limit or a probable error, to read",
    url="https://archive.org/details/comptesrendusheb55acad",
)
MAXWELL_1865 = Source(
    "J. C. Maxwell, 'A dynamical theory of the electromagnetic field', Philosophical "
    "Transactions of the Royal Society 155, 459-512 (1865), Part VI",
    where="the table of the velocity of light beside Weber and Kohlrausch's ratio: Fizeau "
    "314 858 000 m/s, Foucault 298 000 000 m/s, the ratio 310 740 000 m/s (as quoted by M. "
    "Longair, Phil. Trans. R. Soc. A 373, 20140473 (2015))",
    url="https://doi.org/10.1098/rstl.1865.0008",
)
EVENSON_1972 = Source(
    "K. M. Evenson, J. S. Wells, F. R. Petersen, B. L. Danielson and G. W. Day, 'Speed of "
    "light from direct frequency and wavelength measurements of the methane-stabilized "
    "laser', Physical Review Letters 29, 1346-1349 (1972)",
    where="the abstract: the frequency of methane times its measured wavelength gives "
    "299 792 456.2 (1.1) m/sec",
    url="https://tf.nist.gov/general/pdf/312.pdf",
)


def _rows():
    return [
        stated(
            "Rømer: light across the Earth's orbit",
            "22",
            SECOND,
            ROEMER,
            note="in minutes as printed, converted below; no uncertainty, and the orbit's size "
            "in 1676 itself uncertain: history, its comparisons undecided",
        ),
        stated(
            "Fizeau 1849, in air",
            "315300",
            METRE_PER_SECOND,
            FIZEAU_1849,
            note="in km/s as summaries convert it, scaled below; his single figure, no "
            "uncertainty printed, his separate readings still to read",
        ),
        stated(
            "Fizeau 1849, as Maxwell quoted it",
            "314858000",
            METRE_PER_SECOND,
            MAXWELL_1865,
            note="the same experiment in Maxwell's conversion: the two conversions differ by "
            "0.14%, itself a sign that the figure's digits are not its precision",
        ),
        measured(
            "Foucault 1862, in air",
            "298000",
            "500",
            METRE_PER_SECOND,
            FOUCAULT_1862,
            kind="maximum",
            note="in km/s as printed, scaled below; 'accurate to about 500 km/s' read as a "
            "limit of error, sigma = 500/sqrt 3 km/s (DATA.md); read as one standard "
            "deviation instead, the gap would be 3.4 sigma, in tension",
        ),
        stated(
            "Weber and Kohlrausch: the ratio of the units of charge",
            "310740000",
            METRE_PER_SECOND,
            WEBER_KOHLRAUSCH,
            note="a ratio of an electrostatic and an electrodynamic measure of one charge, "
            "with the dimensions of a speed: the bench's prediction of light's speed",
        ),
        measured(
            "Evenson 1972, the methane laser",
            "299792456.2",
            "1.1",
            METRE_PER_SECOND,
            EVENSON_1972,
            note="one standard deviation, as the parenthesis prints it; the last measurement "
            "before the metre's definition of 1983 fixed c",
        ),
    ]


def _scaled(row):
    """A row printed in minutes or km/s, its value converted to seconds or m/s in code."""
    if row.label.startswith("Rømer"):
        row.value = row.value * MINUTE / decimal("1", SECOND)
    elif row.label in ("Fizeau 1849, in air", "Foucault 1862, in air"):
        row.value = row.value * KILOMETRE_PER_SECOND / decimal("1", METRE_PER_SECOND)
        if row.sigma is not None:
            row.sigma = row.sigma * KILOMETRE_PER_SECOND / decimal("1", METRE_PER_SECOND)
    return row


LIGHT_SPEED = Dataset(
    "LIGHT_SPEED",
    "The speed of light measured, and the bench's ratio of units",
    MAXWELL_1865,
    [_scaled(row) for row in _rows()],
    note="Rømer 1676, Fizeau 1849, Foucault 1862, Weber and Kohlrausch 1856, Evenson 1972. "
    "The rows printed without an uncertainty are history: every comparison with them is "
    "undecided until their separate readings are read (docs/sources/TO_READ.md).",
)


def in_air(c):
    """Maxwell's prediction of light's speed in a laboratory's air, c / n, n from 1 to 1.00032."""
    return c / AIR_INDEX


def across_the_orbit(c):
    """Light's time across the diameter of the Earth's orbit, taken as a circle of 1 au,
    2 au / c (Rømer's 22 minutes is a historical statement and decides nothing)."""
    return 2.0 * ASTRONOMICAL_UNIT / c
