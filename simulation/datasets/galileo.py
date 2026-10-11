"""Galileo's working papers, measured: folio 107v's distances and folio 116v's projections.

Folio 107v of Ms. Gal. 72 holds a table of eight distances a ball rolled down a plane in
equal times, in punti. Folio 116v holds the distances a ball rolled from five heights on a
ramp ran across the floor after a horizontal shelf sent it off the table. Neither page
prints an uncertainty. Each table gives one figure that can be tested: the power b of a
law d = c x^b fitted to it in logarithms, its sigma estimated from the scatter about that
power law, which neither theory compared with it is (A0.40, DATA.md, rule 3). The
distances themselves enter as statements. Figures are copied as printed.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from simulation.data import Dataset, Measurement, Source, stated

FOLIO_107V = Source(
    "Galileo Galilei, Ms. Gal. 72, Biblioteca Nazionale Centrale, Florence, folio 107v, in "
    "the electronic representation of the Biblioteca Nazionale Centrale, the Istituto e Museo "
    "di Storia della Scienza and the Max Planck Institute for the History of Science",
    where="folio 107v, text block C01, the table's third column: 32, 130, 298, 526, 824, "
    "1192, 1620, 2104 beside the times 1 to 8",
    url="https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F107_V/C01.HTM",
)
FOLIO_116V = Source(
    "Galileo Galilei, Ms. Gal. 72, folio 116v, as read by S. Drake, Galileo at Work, Chicago "
    "(1978); reprinted by D. A. Dickey and J. T. Arnold, 'Teaching Statistics with Data of "
    "Historic Significance: Galileo's Gravity and Motion Experiments', Journal of Statistics "
    "Education 3, no. 1 (1995)",
    where="Table 1b, 'Galileo's Rolling Ball Data: Ramp + Shelf': distances 1500, 1340, "
    "1328, 1172, 800 punti from release heights 1000, 828, 800, 600, 300 punti above the table",
    url="https://jse.amstat.org/v3n1/datasets.dickey.html",
)

TIMES_107V = ("1", "2", "3", "4", "5", "6", "7", "8")
DISTANCES_107V = ("32", "130", "298", "526", "824", "1192", "1620", "2104")
HEIGHTS_116V = ("1000", "828", "800", "600", "300")
DISTANCES_116V = ("1500", "1340", "1328", "1172", "800")


def power_law(label, xs, ys, source, note):
    """The power b of y = c x^b fitted to printed figures by least squares in logarithms,
    and its standard uncertainty from the scatter about that line, n - 2 degrees of freedom:

        b = S_xy / S_xx,  sigma_b = sqrt(sum r^2 / (n - 2) / S_xx)
    """
    us = [math.log(float(x)) for x in xs]
    vs = [math.log(float(y)) for y in ys]
    n = len(us)
    mu, mv = compensated_sum(us) / n, compensated_sum(vs) / n
    sxx = compensated_sum((u - mu) ** 2 for u in us)
    b = compensated_sum((u - mu) * (v - mv) for u, v in zip(us, vs)) / sxx
    residual = compensated_sum((v - mv - b * (u - mu)) ** 2 for u, v in zip(us, vs))
    sigma = math.sqrt(residual / (n - 2) / sxx)
    return Measurement(label, Quantity(b, DIMENSIONLESS), Quantity(sigma, DIMENSIONLESS),
                       source, note, "scatter about y = c x^b")  # fmt: skip


GALILEO = Dataset(
    "GALILEO",
    "Galileo's folios 107v and 116v: distances in equal times, and distances of projection",
    FOLIO_107V,
    [
        power_law(
            "Folio 107v, the power of the time",
            TIMES_107V,
            DISTANCES_107V,
            FOLIO_107V,
            "d = c n^b fitted to the eight distances; the first read 32 as the electronic "
            "edition transcribes it (Drake reads 33, unread here).",
        ),
        power_law(
            "Folio 116v, the power of the height",
            HEIGHTS_116V,
            DISTANCES_116V,
            FOLIO_116V,
            "d = c h^b fitted to the five distances from the shelf.",
        ),
    ]
    + [
        stated(f"Folio 107v, distance in time {n}", d, DIMENSIONLESS, FOLIO_107V, "In punti.")
        for n, d in zip(TIMES_107V, DISTANCES_107V)
    ]
    + [
        stated(f"Folio 116v, distance from height {h}", d, DIMENSIONLESS, FOLIO_116V, "In punti.")
        for h, d in zip(HEIGHTS_116V, DISTANCES_116V)
    ],
    note="No uncertainty is printed on either folio. Each power's sigma is estimated from the "
    "scatter about a power law with a free power, so it tests any one power: 2 or 1 on 107v, "
    "1/2 or 1 on 116v.",
)


# Galileo's units on folio 107v, as Drake gives them: the punto, the finest division of a
# ruler of 60 parts, 0.94 mm; and the equal time of each of the eight rows, a beat of
# 0.55 s (Drake 1990, p. 10). Neither carries a stated uncertainty, and rivals stand beside
# the punto: 29/30 mm from a line on folio 166r (Drake 1975), 2.29 mm (Vergara Caffarelli
# 2005). A run in punti and tempi reads the same whatever their sizes; they set the scale
# of the drawing alone.
DRAKE_1990 = Source(
    "S. Drake, Galileo: Pioneer Scientist, University of Toronto Press (1990)",
    where="chap. 1, p. 10: 'a ruler ... finely divided into 60 equal parts of 0.94 mm each'; "
    "'a grooved inclined plane slightly over 2100 punti long had been tilted 60 punti'; "
    "'beats of 0.55 second each'",
)
PUNTO = decimal("0.00094", METRE)  # Drake 1990, p. 10
TEMPO = decimal("0.55", SECOND)  # Drake 1990, p. 10: one beat, one row of the table


def folio_107v_acceleration():
    """k in punti per tempo squared, fitted to the eight distances by least squares through
    the origin of d = 1/2 k n^2:

        k = 2 sum(d n^2) / sum(n^4) = 2 x 289198 / 8772
    """
    numerator = sum(int(d) * int(n) ** 2 for n, d in zip(TIMES_107V, DISTANCES_107V))
    denominator = sum(int(n) ** 4 for n in TIMES_107V)
    return Quantity(2 * numerator, DIMENSIONLESS) / denominator
