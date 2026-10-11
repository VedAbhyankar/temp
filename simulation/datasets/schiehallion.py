"""Schiehallion, 1774: Maskelyne's plumb lines, Hutton's reduction, and Newton's hemisphere.

Maskelyne set a zenith sector at a station on each flank of the hill and found the
difference of their latitudes by the stars, from ten stars observed with the sector's plane
facing west and ten with it facing east; the survey across the hill gave the difference the
ground alone would give. The excess is "the sum of the two contrary attractions of the hill".
The twenty single results are repeated readings of one difference, so its sigma is that of
their mean (A0.40, DATA.md rule 2): each face's mean, sigma s / sqrt 10, and the mean of the
two means, as Maskelyne takes it, sigma half their quadrature. The survey's arc carries the
ten feet by which a second series of triangles differs, a tenth of a second, read as a
maximum (sigma 0.1 / sqrt 3).

Hutton computed the hill's pull at the two stations from the survey, ring by ring, "on
supposition that the density of the matter in the hill is equal to the mean density" of the
Earth: the Earth's pull is to the sum of the hill's "as 9933 to 1 very nearly". The observed
11.6 seconds make it 17 804 to 1, so the Earth's mean density is to the hill's as 17 804 to
9933, "almost as 9 to 5", which he judged good "probably to within the fiftieth part": his own
statement of the computation's precision, read as a maximum (sigma 1/50 / sqrt 3 of the
ratio). The hill's rock he took as "common stone", 2 1/2 times water, with no uncertainty, and
so found the Earth 4 1/2 times water. The stone's 2 1/2 is a figure for rock in general,
taken from no measurement of the hill, and its sigma is unknown, so the 4 1/2 is held as a
statement (A0.40): the ratio 17 804 / 9933 is the measured result, with a sigma.

Newton, in the System of the World, wrote that a hemispherical mountain "three miles high and
six broad" will not "draw the plumb-line two minutes out of the perpendicular": an upper
limit. Maskelyne's proposal answered "by a very easy calculation" 1' 18".

All three papers are read in the OCR text of JSTOR's Early Journal Content on archive.org.
Figures are copied as printed (a comma is a decimal point) and converted in code.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Measurement, Source, stated, upper_limit

MASKELYNE_1775 = Source(
    "N. Maskelyne, 'An Account of Observations Made on the Mountain Schehallien for Finding Its "
    "Attraction', Philosophical Transactions of the Royal Society of London 65, 500-542 (1775)",
    where="pp. 528-529: face west, 'the apparent difference of latitude between the two "
    "stations of the observatory, comes out 54,1, 54,7, 54,0, 55,4, 55,0, 55,0, 52,2, 54,0, "
    "54,3, 53,1, respectively; the mean of all which is 54,2'; face east '54,5, 52,3, 56,8, "
    "53,5, 54,5, 57,2, 56,1, 55,3, 54,1, 55,1 respectively; the mean of all which is 55'; 'the "
    "mean of the two means, or 54,6, is to be esteemed the apparent difference of latitude'; "
    "p. 531: 'the distance between the parallels ... 4364,4 feet ... answers to an arc of the "
    "meridian of 42,94. The other series of triangles ... gives the same distance of the "
    "parallels only 10 feet less, and consequently the arc of the meridian only 1/10th of a "
    "second less'; 'The difference 11,6 is to be attributed to the sum of the two contrary "
    "attractions of the hill'. Read in the OCR text of JSTOR's Early Journal Content",
    url="https://archive.org/details/jstor-106220",
)
HUTTON_1778 = Source(
    "C. Hutton, 'An Account of the Calculations Made from the Survey and Measures Taken at "
    "Schehallien, in Order to Ascertain the Mean Density of the Earth', Philosophical "
    "Transactions of the Royal Society of London 68, 689-788 (1778)",
    where="p. 778: 'the effect of the attraction at the Northerly observatory is to that at "
    "the Southern one, nearly as 70 is to 89'; p. 780: 'the whole attraction of the earth is "
    "to the sum of the two contrary attractions of the hill, as the number 87522720 to 8811, "
    "that is, as 9933 to 1 very nearly, on supposition that the density of the matter in the "
    "hill is equal to the mean density of that in the whole earth'; 'as 17804 to 1 nearly, "
    "after allowing for the centrifugal force'; p. 781: 'that of 17804 to 9933, or 1434 to "
    "800 nearly, or almost as 9 to 5'; 'probably to within the fiftieth part, if not the "
    "hundredth part of its true magnitude'; p. 782: 'the density of common stone is to that "
    "of rain water as 2 1/2 to 1'; p. 783: 'the mean density of the whole earth is about "
    "4 1/2 times the density of water'. Read in the OCR text of JSTOR's Early Journal Content",
    url="https://archive.org/details/jstor-106344",
)
MASKELYNE_1772 = Source(
    "N. Maskelyne, 'A Proposal for Measuring the Attraction of Some Hill in This Kingdom by "
    "Astronomical Observations', Philosophical Transactions of the Royal Society of London 65, "
    "495-499 (1775; read 1772)",
    where="p. 496: Newton's remark 'That a mountain of an hemispherical figure, three miles "
    "high and six broad, will not, by its attraction, draw the plumb-line two minutes out of "
    "the perpendicular'; 'It will appear, by a very easy calculation, that such a mountain "
    "would attract the plumb-line 1' 18\" from the perpendicular'. Read in the OCR text of "
    "JSTOR's Early Journal Content",
    url="https://archive.org/details/jstor-106219",
)
SYSTEM_OF_THE_WORLD = Source(
    "I. Newton, A Treatise of the System of the World, in The Mathematical Principles of "
    "Natural Philosophy, tr. A. Motte (New York: D. Adee, 1846)",
    where="'A mountain of an hemispherical figure, three miles high, and six broad, will not, "
    "by its attraction, draw the pendulum two minutes out of the true perpendicular'. Read in "
    "Wikisource's transcription",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1846)/The_System_of_the_World",
)

FACE_WEST = ("54.1", "54.7", "54.0", "55.4", "55.0", "55.0", "52.2", "54.0", "54.3", "53.1")
FACE_EAST = ("54.5", "52.3", "56.8", "53.5", "54.5", "57.2", "56.1", "55.3", "54.1", "55.1")
SURVEY_ARC = "42.94"  # seconds: the arc of the meridian between the stations' parallels
SURVEY_SPREAD = 0.1  # seconds: the second series of triangles, ten feet shorter
HUTTON_EQUAL_DENSITY = "9933"  # the Earth's pull over the sum of the hill's, at one density
HUTTON_OBSERVED = "17804"  # the same, from Maskelyne's 11.6 seconds and the centrifugal force
HUTTON_PRECISION = 1.0 / 50.0  # "probably to within the fiftieth part"
HUTTON_NORTH_SOUTH = ("70", "89")  # the hill's pull at the northern and southern stations
COMMON_STONE = "2.5"  # Hutton's density of the hill's rock over rain water's
HUTTON_DENSITY = "4.5"  # printed "4 1/2"


def _mean_and_sigma(texts):
    values = [float(t) for t in texts]
    centre = compensated_sum(values) / len(values)
    spread = math.sqrt(compensated_sum((v - centre) ** 2 for v in values) / (len(values) - 1) / len(values))
    return centre, spread


def deflection():
    """The sum of the two deflections in seconds: the mean of the two faces' means less the
    survey's arc; sigma the two means' half quadrature with the survey's maximum, 0.1 / sqrt 3."""
    west, west_sigma = _mean_and_sigma(FACE_WEST)
    east, east_sigma = _mean_and_sigma(FACE_EAST)
    sum_seconds = (west + east) / 2.0 - float(SURVEY_ARC)
    sigma = math.hypot(0.5 * math.hypot(west_sigma, east_sigma), SURVEY_SPREAD / math.sqrt(3.0))
    return Measurement(
        "Maskelyne 1774: the sum of the two deflections, seconds",
        decimal(repr(sum_seconds), DIMENSIONLESS),
        decimal(repr(sigma), DIMENSIONLESS),
        MASKELYNE_1775,
        note="Twenty single results, ten on each face of the sector; printed '11,6'",
        basis="the scatter of twenty star results, and the survey's tenth of a second",
    )


def hutton_ratio():
    """The Earth's mean density over the hill's, 17 804 / 9933, Hutton's measured result. Its
    sigma, in quadrature: the deflection's relative sigma, which 17 804 carries, and his
    computation's fiftieth part, read as a maximum (sigma 1/50 / sqrt 3)."""
    found = deflection()
    relative = math.hypot(found.sigma.value / found.value.value,
                          HUTTON_PRECISION / math.sqrt(3.0))  # fmt: skip
    ratio = decimal(HUTTON_OBSERVED, DIMENSIONLESS) / decimal(HUTTON_EQUAL_DENSITY, DIMENSIONLESS)
    return Measurement(
        "Hutton 1778: the Earth's mean density over the hill's",
        ratio,
        decimal(repr(ratio.value * relative), DIMENSIONLESS),
        HUTTON_1778,
        note="Printed '17804 to 9933, or 1434 to 800 nearly, or almost as 9 to 5'",
        basis="the deflection's scatter and Hutton's 'fiftieth part'",
    )


SCHIEHALLION = Dataset(
    "SCHIEHALLION",
    "Schiehallion, 1774: Maskelyne's deflection, Hutton's reduction, Newton's hemisphere",
    MASKELYNE_1775,
    [
        deflection(),
        hutton_ratio(),
        stated("Hutton 1778: the Earth's mean density over water's", HUTTON_DENSITY,
               DIMENSIONLESS, HUTTON_1778, "printed '4 1/2': the ratio 17 804 / 9933 times "
               "common stone's 2 1/2, a figure printed without an uncertainty"),
        stated("Hutton 1778: the Earth's pull over the hill's at one density", HUTTON_EQUAL_DENSITY,
               DIMENSIONLESS, HUTTON_1778, "the sum of the pulls at the two stations"),
        stated("Hutton 1778: the density of common stone over water's", COMMON_STONE,
               DIMENSIONLESS, HUTTON_1778, "printed '2 1/2'"),
        stated("Maskelyne 1772: Newton's hemisphere, the deflection, seconds", "78",
               DIMENSIONLESS, MASKELYNE_1772, "printed 1' 18\"; 'by a very easy calculation'"),
        upper_limit("Newton: the hemisphere's deflection, seconds", "120", "", DIMENSIONLESS,
                    SYSTEM_OF_THE_WORLD, note="'will not ... draw the pendulum two minutes'"),
    ],
    note="Maskelyne's deflection and Hutton's ratio of densities carry sigmas from the papers' "
    "own readings and statement; the rest are statements, and Newton's a bound.",
)
