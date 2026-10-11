"""Joule's paddle-wheel of 1849: the work of falling weights, the water they warmed, and the
five series of Table IX.

The figures are copied as Joule printed them in "On the Mechanical Equivalent of Heat" (read
through the JSTOR scan, as the book's dossier for chapter 5 records). He printed no
uncertainty. His Table IX gives five determinations of one quantity, the work that warms a
pound of water by one degree Fahrenheit, from water, mercury twice and cast iron twice; their
scatter about their mean is the σ of repeated readings (DATA.md, rule 2), and it measures how
well his method reproduced; an error all five shared passes through it unseen. The rise in the water's temperature
takes the same share of its value as its σ.

The modern figures convert his units: the international pound and foot (exact since 1959),
the grain (exact, 64.79891 mg), the British thermal unit at 59 deg F and the foot pound-force
(NIST SP 811), and the normal gravity of GRS80 at his house, Oak Field, Manchester, which sets
the weight of his pound: Joule's foot-pound is a pound's weight in Manchester raised one foot.
"""

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND_SQUARED,
    Quantity,
    decimal,
    sqrt,
)
from engine.tier1_vectors import angles
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy.units import JOULE
from simulation.data import Dataset, Measurement, Source, stated

JOULE_1850 = Source(
    "J. P. Joule, 'On the Mechanical Equivalent of Heat', Philosophical Transactions of the "
    "Royal Society of London 140, 61-82 (1850), dated Oak Field, 4 June 1849",
    where="pp. 64-66 (the apparatus: leaden weights of about 29 lb on strings over rollers, a "
    "fall of about 63 inches at 2.42 inches a second, twenty falls an experiment); pp. 69-70 "
    "(the mean of the experiments on water: 6067.114 ft lb of work less friction and the "
    "weights' speed at the floor; a rise of 0.563209 deg F in 97470.2 grains of water, the "
    "vessel and paddle counted as their equivalent of water); p. 82, Table IX",
    url="http://www.jstor.org/stable/108427",
)
NIST_SP811 = Source(
    "A. Thompson and B. N. Taylor, Guide for the Use of the International System of Units "
    "(SI), NIST Special Publication 811 (2008)",
    where="Appendix B.8, p. 45 (British thermal unit at 59 deg F, 1.054 80 kJ) and p. 49 "
    "(foot pound-force, 1.355 818 J)",
    url="https://www.nist.gov/pml/special-publication-811",
)
GRS80 = Source(
    "H. Moritz, 'Geodetic Reference System 1980', Journal of Geodesy 74, 128-133 (2000)",
    where="Somigliana's normal gravity, gamma = gamma_e (1 + k sin^2 phi) / sqrt(1 - e^2 sin^2 "
    "phi), gamma_e = 9.7803267715 m/s^2, k = 0.001931851353, e^2 = 0.00669438002290",
)

# Table IX, p. 82: (series, material, in air, reduced to a vacuum), ft lb per lb per deg F.
# Series 2's in-vacuo figure is torn in the scan and restored from the printed mean of
# series 2 and 3, 774.083 (the book's dossier for chapter 5).
TABLE_IX = (
    (1, "water", "773.640", "772.692"),
    (2, "mercury", "773.762", "772.814"),
    (3, "mercury", "776.303", "775.352"),
    (4, "cast iron", "776.997", "776.045"),
    (5, "cast iron", "774.880", "773.930"),
)

WORK_FOOT_POUNDS = "6067.114"  # p. 69: the mean work of twenty falls, corrected
RISE_FAHRENHEIT = "0.563209"  # p. 70: the water's mean rise, corrected for the room
WATER_GRAINS = "97470.2"  # p. 70: the water and the vessel's equivalent, weighed in air
FALLS = 20  # p. 66: the weights were wound up and let fall twenty times
FALL_INCHES = "63"  # p. 66: "about 63 inches"
SPEED_INCHES_PER_SECOND = "2.42"  # p. 66: the weights' steady speed
WEIGHT_POUNDS = "29"  # p. 66: "about 29 lb" each, two weights

POUND = decimal("0.45359237", KILOGRAM)  # exact by definition (1959)
FOOT = decimal("0.3048", METRE)  # exact by definition (1959)
INCH = FOOT / 12.0  # 0.0254 m, exact
GRAIN = POUND / 7000.0  # 64.79891 mg, exact by definition (1959)
BTU_59F = decimal("1054.80", JOULE)  # SP 811, p. 45: warms a pound of water 1 deg F at 59 deg F
FAHRENHEIT_DEGREE = decimal("5", DIMENSIONLESS) / 9.0  # a degree Fahrenheit is 5/9 K, exact

# Oak Field, Whalley Range, Manchester, the paper's dateline: latitude 53.45 deg N (an
# Ordnance Survey map reading, untraced to a printed source; 0.1 deg moves g by 1e-5 of
# itself, and the house's height above the sea, some 40 m, by 1.2e-5, both below the
# comparison's 1.9e-3).
LATITUDE_DEGREES = "53.45"


def table_ix_scatter():
    """The five in-vacuo values' mean and their standard deviation, n - 1 = 4 degrees of
    freedom: s = sqrt(sum (x - mean)^2 / 4), 774.1666 and 1.4995 ft lb."""
    values = [float(vacuo) for _, _, _, vacuo in TABLE_IX]
    mean = compensated_sum(values) / len(values)
    s = (compensated_sum((x - mean) ** 2 for x in values) / (len(values) - 1)) ** 0.5
    return mean, s


def rise_measurement():
    """Joule's rise, 0.563209 deg F, its σ the share of it that Table IX's scatter is of the
    five series' mean (DATA.md, rule 2: repeated determinations of one quantity)."""
    mean, s = table_ix_scatter()
    rise = decimal(RISE_FAHRENHEIT, DIMENSIONLESS)
    return Measurement(
        "Joule 1849, the water's rise in twenty falls, deg F",
        rise,
        Quantity(rise.value * s / mean, DIMENSIONLESS),
        JOULE_1850,
        "Mean of the experiments on water, corrected for the room. Its σ is the share of the "
        "rise that Table IX's scatter, 1.4995 ft lb about 774.1666, is: 0.19 %.",
        "scatter of Table IX's five series (DATA.md, rule 2)",
    )


JOULE = Dataset(
    "JOULE",
    "Joule's paddle-wheel of 1849: work, water, warming and Table IX",
    JOULE_1850,
    [rise_measurement()]
    + [
        stated(f"Table IX, series {n} ({material}), in vacuo, ft lb per lb deg F", vacuo,
               DIMENSIONLESS, JOULE_1850, f"In air {air}.")  # fmt: skip
        for n, material, air, vacuo in TABLE_IX
    ]
    + [
        stated("Work of twenty falls, corrected, ft lb", WORK_FOOT_POUNDS, DIMENSIONLESS,
               JOULE_1850, "Friction of the rollers and the weights' speed at the floor taken "
               "away; a foot-pound is a pound's weight in Manchester raised a foot."),
        stated("Water and the vessel's equivalent, grains, weighed in air", WATER_GRAINS,
               DIMENSIONLESS, JOULE_1850, "13.92 lb."),
        stated("Fall of the weights, inches", FALL_INCHES, DIMENSIONLESS, JOULE_1850, "About."),
        stated("Steady speed of the weights, inches a second", SPEED_INCHES_PER_SECOND,
               DIMENSIONLESS, JOULE_1850, ""),
        stated("Each leaden weight, lb", WEIGHT_POUNDS, DIMENSIONLESS, JOULE_1850,
               "About; two of them, or two of about 10 lb in other series."),
    ],  # fmt: skip
    note="Joule printed no uncertainty. Table IX's five series measure one equivalent; their "
    "scatter, 1.4995 ft lb with four degrees of freedom, is the σ of repeated determinations, "
    "and misses an error all five shared (a thermometer's scale).",
)


def manchester_gravity():
    """GRS80's normal gravity at Oak Field's latitude, at sea level:
    gamma = gamma_e (1 + k sin^2 phi) / sqrt(1 - e^2 sin^2 phi), 9.81374 m/s^2 at 53.45 deg."""
    phi = angles.degrees(decimal(LATITUDE_DEGREES, DIMENSIONLESS))
    s2 = angles.sin(phi) * angles.sin(phi)
    k, e2 = decimal("0.001931851353", DIMENSIONLESS), decimal("0.00669438002290", DIMENSIONLESS)
    root = sqrt(1.0 - e2 * s2)
    return decimal("9.7803267715", METRE_PER_SECOND_SQUARED) * (1.0 + k * s2) / root
