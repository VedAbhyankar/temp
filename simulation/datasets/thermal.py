"""The measurements Tier 12's gas is set against: Boyle's table of the condensation of the air,
and the source of Miller and Kusch's atomic beams, each with its provenance (docs/DATA.md).

Boyle printed no uncertainty. His column D, the mercury the shut air bears, is read here with
a sigma estimated from the table's own scatter about his hypothesis, D A constant (DATA.md,
rule 3): a share of each reading, the same for every row. Such a sigma measures how well the
rows follow that hypothesis, so it cannot test it; it can set a different model beside the
table, and the residuals' pattern can be read for a trend.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Source, scatter_estimated

BOYLE = Source(
    "R. Boyle, 'A Defence of the Doctrine Touching the Spring and Weight of the Air', in New "
    "Experiments Physico-Mechanical, Touching the Spring of the Air, 2nd edition (London, "
    "1662), part II, chapter V",
    where="'A Table of the Condensation of the Air', columns A (equal spaces of the shorter "
    "leg holding the same air) and D (the aggregate of the mercury added, B, and the "
    "atmosphere's column, C = 29 2/16 inches); transcribed by C. Giunta, Le Moyne College, "
    "Classic Chemistry, 'Boyle's Law: Formulation'. The rows were matched through a web "
    "search of that page on 2026-10-06; the page itself could not be fetched",
    url="https://web.lemoyne.edu/giunta/classicalcs/boyleform.html",
)
MILLER_KUSCH = Source(
    "R. C. Miller and P. Kusch, 'Velocity distributions in potassium and thallium atomic "
    "beams', Physical Review 99, 1314-1321 (1955)",
    where="the abstract: the observed distribution agrees 'very good' with the one deduced "
    "from a Maxwellian oven and an ideal aperture; the data points, in the paper's figures, "
    "are unread",
    url="https://doi.org/10.1103/PhysRev.99.1314",
)

# Column A, the spaces, and column D, the inches of mercury the air bore, as Boyle printed
# them: whole inches and sixteenths.
BOYLE_ROWS = (
    (48, "29 2/16"), (46, "30 9/16"), (44, "31 15/16"), (42, "33 8/16"), (40, "35 5/16"),
    (38, "37"), (36, "39 5/16"), (34, "41 10/16"), (32, "44 3/16"), (30, "47 1/16"),
    (28, "50 5/16"), (26, "54 5/16"), (24, "58 13/16"), (23, "61 5/16"), (22, "64 1/16"),
    (21, "67 1/16"), (20, "70 11/16"), (19, "74 2/16"), (18, "77 14/16"), (17, "82 12/16"),
    (16, "87 14/16"), (15, "93 1/16"), (14, "100 7/16"), (13, "107 13/16"), (12, "117 9/16"),
)  # fmt: skip


def decimal_text(printed):
    """Boyle's "29 2/16" as the decimal text "29.125": a sixteenth is exactly 0.0625."""
    whole, _, fraction = printed.partition(" ")
    sixteenths = int(fraction.split("/")[0]) if fraction else 0
    if fraction and fraction.split("/")[1] != "16":
        raise ValueError(f"Boyle's column D is printed in sixteenths, not {printed!r}")
    return f"{int(whole) + sixteenths / 16:.4f}"


def boyle_hypothesis_constant():
    """K in D = K / A, fitted to the whole table: ln K, the mean of ln(D A)."""
    logs = [math.log(float(decimal_text(d)) * a) for a, d in BOYLE_ROWS]
    return math.exp(math.fsum(logs) / len(logs))


def _boyle_measurements():
    constant = boyle_hypothesis_constant()
    return scatter_estimated(
        [f"Boyle's air at {a} spaces: inches of mercury borne" for a, _ in BOYLE_ROWS],
        [decimal_text(d) for _, d in BOYLE_ROWS],
        DIMENSIONLESS,
        "Boyle's hypothesis, D A constant",
        [decimal(repr(constant / a), DIMENSIONLESS) for a, _ in BOYLE_ROWS],
        1,
        BOYLE,
        note="column D in inches of mercury, a count of inches; the comparisons use ratios",
    )


THERMAL = Dataset(
    "THERMAL",
    "Boyle's condensation of the air (1662)",
    BOYLE,
    _boyle_measurements(),
    note="Miller and Kusch's beam (1955) is cited by its abstract; its points are unread and "
    "enter no comparison until they are read from the paper (DATA.md).",
)


def boyle_row(spaces):
    """The measurement of Boyle's column D at `spaces` of the shorter leg."""
    return THERMAL[f"Boyle's air at {spaces} spaces: inches of mercury borne"]
