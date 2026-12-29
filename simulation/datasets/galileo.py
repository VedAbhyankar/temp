"""Galileo's working papers, measured: folio 107v's distances and folio 116v's projections.

Folio 107v of Ms. Gal. 72 holds a table of eight distances a ball rolled down a plane in
equal times, in punti. Folio 116v holds the distances a ball rolled from five heights on a
ramp ran across the floor after a horizontal shelf sent it off the table. Neither page
prints an uncertainty. Each table gives one figure that can be tested: the power b of a
law d = c x^b fitted to it in logarithms, its sigma estimated from the scatter about that
power law, which neither theory compared with it is (A0.40, DATA.md, rule 3). The
distances themselves enter at the least count of one punto, the ruler's finest division (Drake 1990). Figures are copied as printed.
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from simulation.epistemic.data import (
    Dataset,
    Measurement,
    Source,
    measured,
    scatter_estimated,
    stated,
)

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
    mu, mv = sum(us) / n, sum(vs) / n
    sxx = sum((u - mu) ** 2 for u in us)
    b = sum((u - mu) * (v - mv) for u, v in zip(us, vs)) / sxx
    residual = sum((v - mv - b * (u - mu)) ** 2 for u, v in zip(us, vs))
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
    # whole punti: least count 1 punto, sigma 1/(2 sqrt 3) = 0.289 punti (kind "least count")
    + [
        measured(f"Folio 107v, distance in time {n}", d, "1", DIMENSIONLESS, FOLIO_107V,
                 kind="least count",
                 note="In punti; least count one punto, the ruler's finest division (Drake 1990, p. 10).")
        for n, d in zip(TIMES_107V, DISTANCES_107V)
    ]
    + [
        measured(f"Folio 116v, distance from height {h}", d, "1", DIMENSIONLESS, FOLIO_116V,
                 kind="least count",
                 note="In punti; least count one punto, the ruler's finest division (Drake 1990, p. 10).")
        for h, d in zip(HEIGHTS_116V, DISTANCES_116V)
    ],
    note="No uncertainty is printed on either folio. Each distance carries the least count of "
    "its whole punto. Each power's sigma is estimated from the scatter about a power law with "
    "a free power, so it tests any one power: 2 or 1 on 107v, 1/2 or 1 on 116v.",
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


# Folio 116v's table. The folio prints the five release heights and the five distances; the
# height of the shelf above the floor, 828 punti, is Drake's reading of the page, quoted in
# the secondary accounts of the folio. It has not been checked here against Drake's 1979
# edition of the notes, Naylor or Hill, so it stands as quoted and unverified, with no
# uncertainty. The Museo Galileo's catalogue and an INAF abstract (2023, indico.ict.inaf.it,
# event 2338) give the same reading, 828 punti, 77.7 cm; neither is primary. The punto's
# length, 0.94 mm, is Drake's ruler (DRAKE_1990); his other reading, 29/30 mm from folio
# 166r, differs by 0.027 mm. A distance in punti from a height in punti
# does not depend on that length: d = sqrt(20 h H / 7) holds g and the unit nowhere.
TABLE_116V_SOURCE = Source(
    "S. Drake's reading of Ms. Gal. 72, folio 116v, as quoted in secondary accounts "
    "(Drake, Galileo at Work, 1978; Drake and MacLachlan, Scientific American 232, 1975); "
    "not checked against Drake, Annali dell'Istituto e Museo di Storia della Scienza (1979)",
    where="the shelf's height above the floor, 828 punti: quoted, unverified",
)
TABLE_116V = "828"  # punti, quoted and unverified (TABLE_116V_SOURCE)
PUNTO_166R = decimal("0.000966666666666667", METRE)  # 29/30 mm, Drake 1975, folio 166r

# Stop 1 (docs/project/stops/stop01_specs.md, section 1.1): the roots Galileo wrote on folio 116v. Each written
# root n is the range [n, n + 1) punti, a cut of the exact root (a rounding would write another integer).
CALCULATIONS_116V_SOURCE = Source(
    "Galileo Galilei, Notes on Motion, folio 116v (Ms. Gal. 72, Museo Galileo, Florence), the calculations of "
    "blocks C01, C06, C07, C08 and C10, as transcribed in the electronic edition of the Max Planck Institute for "
    "the History of Science, 'Galileo's Notes on Motion' (read 2026-11-30)",
    where="block C06, 1306 (height 800); C07, 1329 (height 828); C08, 1460 (from 2667 x 800); C01, 1131 "
    "(height 600); C10, 115[9] (the edition's brackets kept)",
    url="https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F116_V/C01.HTM",
)
CALCULATIONS_116V = Dataset(
    "CALCULATIONS_116V",
    "The roots written on folio 116v: each written integer as the range [n, n + 1) punti",
    CALCULATIONS_116V_SOURCE,
    [
        stated(
            f"Folio 116v, block {block}: written root {n} punti",
            f"{n}.5",  # the midpoint of [n, n + 1) punti; the least count is one punto (radius 0.5)
            DIMENSIONLESS,
            CALCULATIONS_116V_SOURCE,
            f"Block {block} of the edition; the least count is one punto, the range [{n}, {n + 1}) punti.",
        )
        for block, n in (("C06", 1306), ("C07", 1329), ("C08", 1460), ("C01", 1131), ("C10", 1159))
    ],
    note="The exact roots of the folio's own inputs are 1306.39, 1329.06, 1460.68, 1131.37 and 1159.66 punti "
    "(tests and the explainer GALILEOS_TRUNCATED_ROOTS); the written roots are cuts, as the spec's section 3 states.",
)


def folio_116v_landings(predictions):
    """Galileo's five distances, each sigma estimated from their scatter about d = c h^(1/2)
    with c fitted (A0.40, DATA.md, rule 3): r_i = ln(d_i / (c h_i^(1/2))), s = 1.41 %, so
    sigma = 11 punti at 800 and 21 punti at 1500. The sigma cannot test the power 1/2 it was
    fitted with; it tests a coefficient c set from elsewhere, such as the table's height.

    predictions: the fitted model's distance at each height, in the order of HEIGHTS_116V."""
    return scatter_estimated(
        [f"Folio 116v, distance from height {h}" for h in HEIGHTS_116V],
        DISTANCES_116V,
        DIMENSIONLESS,
        "d = c h^(1/2), c fitted",
        predictions,
        1,
        FOLIO_116V,
        "In punti.",
    )


def folio_116v_coefficient():
    """c of d = c h^(1/2) fitted to the five distances in logarithms, punti^(1/2):

        ln c = (1/n) sum (ln d_i - 1/2 ln h_i) = ln 46.994
    """
    logs = [math.log(int(d)) - 0.5 * math.log(int(h)) for h, d in zip(HEIGHTS_116V, DISTANCES_116V)]
    return math.exp(sum(logs) / len(logs))


FOLIO_116V_LANDINGS = folio_116v_landings(
    [Quantity(folio_116v_coefficient() * math.sqrt(int(h)), DIMENSIONLESS) for h in HEIGHTS_116V]
)
