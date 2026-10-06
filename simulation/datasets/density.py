"""The Earth's mean density, measured: Cavendish's torsion balance, and Maskelyne's hill.

Cavendish hung two small lead balls on a torsion arm and swung two great ones beside them;
from the arm's deflection and its time of vibration he found the Earth's mean density "5.48
times greater than that of water", and judged that the extreme results "do not differ from
the mean by more than ,38": the source's own statement of its precision, read here as a
bound the mean's error stays within (A0.40, kind "maximum", sigma = 0.38 / sqrt(3)). In the
same pages he reports Maskelyne's figure from the hill Schehallien. Figures are copied as
printed (Cavendish's comma is a decimal point).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Dimension, Quantity
from simulation.data import Dataset, Source, measured, stated

CAVENDISH_1798 = Source(
    "H. Cavendish, 'Experiments to determine the Density of the Earth', Philosophical "
    "Transactions of the Royal Society of London 88, 469-526 (1798)",
    where="pp. 521-522: 'the density of the earth comes out 5.48 times greater than that of "
    "water'; 'the extreme results do not differ from the mean by more than ,38'; 'it seems "
    "very unlikely that the density of the earth should differ from 5,48 by so much as' that; "
    "Maskelyne's Schehallien, 'the density of the earth is 4 1/2 times that of water'",
    url="https://jhanley.biostat.mcgill.ca/bios601/Mean-Quantile/Cavendish1798.pdf",
)

# Water's density, the unit Cavendish's figure is in. He states no temperature; liquid water
# at one atmosphere lies between 995.6 kg/m^3 (30 C) and 1000.0 kg/m^3 (4 C). This range,
# 995 to 1001 kg/m^3, holds it with room to spare; its table is to be read
# (docs/sources/TO_READ.md), and it narrows nothing that Cavendish's 7 percent does not swamp.
WATER = Quantity(998.0, Dimension(length=-3, mass=1), radius=3.0)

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
    note="Densities as multiples of water's. Cavendish states no temperature for his water.",
)
