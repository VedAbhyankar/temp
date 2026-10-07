"""Predictions Newton's law made, and what the sky did: Halley's comet's return of 1759,
Neptune's place in 1846. Each figure as its source prints it; read on 2026-10-07.

Halley's own words are read in the Latin of the Synopsis (Phil. Trans. 24, 1705), in the
Royal Society's text as the Philosophical Transactions archive's OCR gives it
(jimclifford.ca/philosophical-transactions-ocr-1665-1869, jstor-102980 and jstor-106636); his later
reckoning for Jupiter's delay, and Clairaut's date, in Maskelyne's account of 1786, read the
same way. Clairaut's exact day, 13 April 1759 with a month's margin, is given by histories
whose pages were not read (docs/sources/TO_READ.md), and stays out. The observed perihelion
is the time of perihelion of the orbit fitted to the 718 observations of 1759 to 1911
(Horizons record 90000027, "SAO/1759"); Horizons prints no uncertainty for it.

Le Verrier's elements and his place for the planet are read in the Comptes rendus 23 (1846),
from the Internet Archive's scan of the volume (identifier comptesrendusheb23acad), pages
430 to 433 (its first page unread); Galle's observation and Le Verrier's comparison, from his note of 5 October,
pages 658 to 659. None prints an uncertainty: each is a statement (A0.40), and each
comparison beside it is undecided, its separation quoted.

Conventions: docs/DATA.md.
"""

from decimal import Decimal

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND
from simulation.data import Dataset, Source, stated
from simulation.datasets.horizons import HORIZONS

HALLEY_1705 = Source(
    "E. Halley, 'Astronomiae cometicae synopsis', Philosophical Transactions 24, 1882-1899 "
    "(1704-1705); in English as 'A Synopsis of the Astronomy of Comets' (London, 1705)",
    "the paragraph after the table of elements: 'Unde ausim ejusdem reditum fidenter "
    "praedicere, anno scil. 1758'",
    "https://www.jstor.org/stable/102980",
)
MASKELYNE_1786 = Source(
    "N. Maskelyne, 'Advertisement of the expected return of the comet of 1532 and 1661 in "
    "the year 1788', Philosophical Transactions 76 (1786), article XXIV, 7 pages",
    "its first two paragraphs: Halley's 'latter end of the year 1758, or the beginning of 1759'; Clairaut "
    "'predicted its return to its perihelion by the middle of April; it came about the middle "
    "of March, only a month sooner'",
    "https://www.jstor.org/stable/106636",
)
LE_VERRIER_AUGUST = Source(
    "U. J. Le Verrier, 'Sur la planete qui produit les anomalies observees dans le mouvement "
    "d'Uranus. Determination de sa masse, de son orbite et de sa position actuelle', Comptes "
    "rendus hebdomadaires des seances de l'Academie des sciences 23 (31 August 1846)",
    "pp. 432-433: the elements, longitudes from the equinox of 1 January 1847, and "
    "'Longitude heliocentrique vraie ... 326 deg 32'' for 1 January 1847",
    "https://archive.org/details/comptesrendusheb23acad",
)
LE_VERRIER_OCTOBER = Source(
    "U. J. Le Verrier, note of 5 October 1846 with its postscript on Galle's observation, "
    "Comptes rendus 23, 657-659 (1846)",
    "p. 659: Galle's place of 23 September, 12 h 0 m 14.6 s Berlin mean time, reduced to the "
    "heliocentric longitude 326 deg 52', and to 1 January 1847, 327 deg 24'; 'Difference "
    "0 deg 52''",
    "https://archive.org/details/comptesrendusheb23acad",
)

# The observed return: Horizons record 90000027 (SAO/1759), TP = 2363592.5622999999 JD TDB,
# 1759 March 13.06. Set as the time after 1759 March 1.0 TDB (JD 2363580.5), worked exactly.
MARCH_1759 = "2363580.5"
OBSERVED_RETURN = str((Decimal("2363592.5622999999") - Decimal(MARCH_1759)) * Decimal(86400))


PREDICTIONS = Dataset(
    "predictions",
    "Newton's law predicts: Halley's comet's return, Neptune's place",
    HORIZONS,
    [
        stated(
            "Halley's comet's perihelion of 1759, after 1759 March 1.0 TDB",
            OBSERVED_RETURN,
            SECOND,
            HORIZONS,
            "record 90000027 (SAO/1759): TP 1759 March 13.0623 TDB; no uncertainty printed",
        ),
        stated("Halley's year of the return (1705)", "1758", DIMENSIONLESS, HALLEY_1705),
        stated(
            "Le Verrier's true heliocentric longitude of the planet, 1 January 1847, in degrees",
            "326.5333333333333",
            DIMENSIONLESS,
            LE_VERRIER_AUGUST,
            "326 deg 32' as printed",
        ),
        stated(
            "Le Verrier's distance of the planet from the Sun, 1 January 1847, in AU",
            "33.06",
            DIMENSIONLESS,
            LE_VERRIER_AUGUST,
        ),
        stated(
            "Le Verrier's semi-major axis of the planet, in AU",
            "36.154",
            DIMENSIONLESS,
            LE_VERRIER_AUGUST,
        ),
        stated(
            "Le Verrier's eccentricity of the planet",
            "0.10761",
            DIMENSIONLESS,
            LE_VERRIER_AUGUST,
        ),
        stated(
            "Galle's planet, heliocentric longitude 23 September 1846, in degrees",
            "326.8666666666667",
            DIMENSIONLESS,
            LE_VERRIER_OCTOBER,
            "326 deg 52' as printed, reduced from Galle's place by Le Verrier",
        ),
        stated(
            "Galle's planet carried to 1 January 1847, heliocentric longitude, in degrees",
            "327.4",
            DIMENSIONLESS,
            LE_VERRIER_OCTOBER,
            "327 deg 24' as printed; the difference from 326 deg 32', 0 deg 52'",
        ),
    ],
    "Statements: none of these sources prints an uncertainty (A0.40). The longitudes are "
    "counted from the mean equinox of 1 January 1847.",
)
