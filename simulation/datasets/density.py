"""The Earth's mean density, measured: Cavendish's torsion balance, and Maskelyne's hill.

Cavendish hung two small lead balls on a torsion arm and swung two great ones beside them;
from the arm's deflection and its time of vibration he found the Earth's mean density "5.48
times greater than that of water", and judged that the extreme results "do not differ from
the mean by more than ,38": the source's own statement of its precision, read here as a
bound the mean's error stays within (A0.40, kind "maximum", sigma = 0.38 / sqrt(3)). In the
same pages he reports Maskelyne's figure from the hill Schehallien. Figures are copied as
printed (Cavendish's comma is a decimal point).
"""

from mathematics.core.quantity import DIMENSIONLESS, Dimension, Quantity
from simulation.epistemic.data import Dataset, Source, measured, stated

CAVENDISH_1798 = Source(
    "H. Cavendish, 'Experiments to determine the Density of the Earth', Philosophical "
    "Transactions of the Royal Society of London 88, 469-526 (1798)",
    where="pp. 521-522: 'the density of the earth comes out 5.48 times greater than that of "
    "water'; 'the extreme results do not differ from the mean by more than ,38'; 'it seems "
    "very unlikely that the density of the earth should differ from 5,48 by so much as' that; "
    "Maskelyne's Schehallien, 'the density of the earth is 4 1/2 times that of water'",
    url="https://jhanley.biostat.mcgill.ca/bios601/Mean-Quantile/Cavendish1798.pdf",
)

# Water's density, the unit Cavendish's figure is in. His paper prints no temperature for water.
# The only temperatures it prints are the room's: the thermometer in the air read 53.1 degrees
# at the lowest in the tables (experiment VIII, 23 September) and 62.5 at the highest (the
# lamp experiment, "from 61 to 62 1/2", p. 492); the scale is unprinted and read as Fahrenheit,
# since 53 to 62 degrees Celsius is no English room. Those readings leave out the summer
# experiments, whose air is not printed. Water in a room that held ice and a thermometer
# reading 62.5 degrees lies between 0 and 40 degrees Celsius, so that span is the range used: it
# holds every temperature the paper could mean, and it is the span of Tanaka's table.
#
# Tanaka et al.'s water density formula (Metrologia 38, 301-309, 2001), as the coefficients are
# printed in the chempy package's implementation of it (pythonhosted.org/chempy, module
# water_density_tanaka_2001): rho = a5 [1 - (t + a1)^2 (t + a2) / (a3 (t + a4))], t in degrees
# Celsius, for air-free VSMOW water at one atmosphere. The paper's own table and its stated
# uncertainty (parts per million) are unread (docs/project/sources/TO_READ.md); the formula's width
# over 0 to 40 degrees is 0.78 percent, and Cavendish's own is 4 percent.
TANAKA_2001 = Source(
    "M. Tanaka, G. Girard, R. Davis, A. Peuto and N. Bignell, 'Recommended table for the "
    "density of water between 0 C and 40 C based on recent experimental reports', Metrologia "
    "38, 301-309 (2001), doi 10.1088/0026-1394/38/4/3",
    where="the formula's coefficients a1 = -3.983035, a2 = 301.797, a3 = 522528.9, "
    "a4 = 69.34881, a5 = 999.974950, read in the chempy package's implementation of the "
    "formula; the paper itself is unread",
    url="https://pythonhosted.org/chempy/_modules/chempy/properties/water_density_tanaka_2001.html",
)
TANAKA = ("-3.983035", "301.797", "522528.9", "69.34881", "999.974950")


def water_density(celsius):
    """Tanaka et al.'s density of water at a temperature in degrees Celsius, 0 to 40, in kg/m^3."""
    a1, a2, a3, a4, a5 = (float(figure) for figure in TANAKA)
    return a5 * (1.0 - (celsius + a1) ** 2 * (celsius + a2) / (a3 * (celsius + a4)))


def _water_range():
    """The density range of liquid water between 0 and 40 degrees Celsius: its greatest value is
    a5 where the formula's square vanishes (at 3.983 C), its least at one end of the span. The
    radius adds the floats' rounding, a thousandth of a part per million."""
    greatest = float(TANAKA[4])
    least = min(water_density(0.0), water_density(40.0))
    return Quantity(
        (greatest + least) / 2.0,
        Dimension(length=-3, mass=1),
        radius=(greatest - least) / 2.0 + 1e-9,
    )


WATER = _water_range()

DENSITY = Dataset(
    "DENSITY",
    "The Earth's mean density: Cavendish's torsion balance and Maskelyne's hill",
    CAVENDISH_1798,
    [
        measured(
            "Cavendish, the Earth's density over water's",
            "5.48",
            "0.38",
            DIMENSIONLESS,
            CAVENDISH_1798,
            kind="maximum",
            note="The mean of 29 results; Cavendish judges its error no larger than the "
            "extremes' distance from it, 0.38. Baily found in 1843 that the third result "
            "was added as 5.88 for 4.88, which lowers the mean to 5.448 (unread here).",
        ),
        stated(
            "Maskelyne's Schehallien, as Cavendish reports it",
            "4.5",
            DIMENSIONLESS,
            CAVENDISH_1798,
            note="Printed '4 1/2'; the pull of a Scottish mountain on a plumb line, with the "
            "hill's density guessed from its rock. No uncertainty is printed.",
        ),
    ],
    note="Densities as multiples of water's. Cavendish states no temperature for his water: the "
    "range of water's density is that of 0 to 40 degrees Celsius (Tanaka et al., 2001).",
)
