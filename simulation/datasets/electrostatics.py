"""The inverse square of the electric force, as measured: Coulomb's torsion balance of 1785 and
the null tests of the shell, from Cavendish's 1/50 to the bound of 1971 (docs/DATA.md).

Coulomb printed his three trials without an uncertainty. Each is held twice: as he printed it,
a statement with no verdict, and with a sigma estimated from the trials' scatter about the
inverse square read through the balance's geometry (the chord between the balls and the arm
of the push), the scale fitted to all three, labelled so (DATA.md, rule 3). That sigma measures
how well three trials share one scale; it cannot test the law.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from simulation.data import Dataset, Source, measured, scatter_estimated, stated, upper_limit

COULOMB_MEMOIR = Source(
    "C.-A. Coulomb, 'Premier mémoire sur l'électricité et le magnétisme', Mémoires de "
    "l'Académie Royale des Sciences, année 1785 (Paris, 1788), pp. 569-577",
    where="pp. 573-574: the three trials, the micrometer turned 0, 126 and 567 degrees, the "
    "balls 36, 18 and 8 1/2 degrees apart; p. 574 prints the third trial's total as 576 "
    "degrees, four times the second trial's 144, while the readings 567 + 8 1/2 sum to 575 1/2; "
    "p. 574 the needle's rest uncertain by 2 or 3 degrees; p. 575 the leak, a degree in three "
    "minutes at 30 degrees under 50 of torsion. Read 2026-10-08 from the scan of the Natural "
    "History Museum, London's copy (Internet Archive, leaves 762-768: the page image of leaf "
    "n767, and the OCR text), agreeing with docs/book/dossiers/17.md; Gallica refused the fetch",
    url="https://archive.org/details/histoiredelacad85hist/page/n767/mode/1up",
)
CAVENDISH = Source(
    "H. Cavendish (1772-73), in J. C. Maxwell (ed.), The Electrical Researches of the "
    "Honourable Henry Cavendish (Cambridge University Press, 1879); as analysed by I. "
    "Falconer, arXiv:1608.01520 (2016)",
    where="Cavendish's bound of 1/50, and Maxwell and MacAlister's repetition, 1/21600, in the "
    "editor's notes; both read from Falconer's account",
    url="https://arxiv.org/abs/1608.01520",
)
PLIMPTON_LAWTON = Source(
    "S. J. Plimpton and W. E. Lawton, 'A very accurate test of Coulomb's law of force between "
    "charges', Physical Review 50, 1066-1071 (1936)",
    where="the abstract: |delta| < 2 x 10^-9, two concentric shells, the outer driven at 3 kV",
    url="https://doi.org/10.1103/PhysRev.50.1066",
)
WILLIAMS_FALLER_HILL = Source(
    "E. R. Williams, J. E. Faller and H. A. Hill, 'New experimental test of Coulomb's law: a "
    "laboratory upper limit on the photon rest mass', Physical Review Letters 26, 721-724 (1971)",
    where="the abstract: delta = (2.7 +- 3.1) x 10^-16",
    url="https://doi.org/10.1103/PhysRevLett.26.721",
)

SEPARATIONS = (36.0, 18.0, 8.5)  # degrees, the three trials
TORSIONS = ("36", "144", "576")  # degrees as printed: 0 + 36, 126 + 18, and 576 for 567 + 8 1/2 (p. 574)


def _balance(theta_degrees):
    """The inverse square through the balance: torsion as cos(theta/2) / sin^2(theta/2)."""
    half = math.radians(theta_degrees) / 2.0
    return math.cos(half) / math.sin(half) ** 2


def _fitted():
    """The scale fitted to all three trials, the mean of ln(torsion / shape)."""
    shapes = [_balance(t) for t in SEPARATIONS]
    scale = math.exp(sum(math.log(float(t) / s) for t, s in zip(TORSIONS, shapes)) / 3.0)
    return [Quantity(scale * s, DIMENSIONLESS) for s in shapes]


def _labels(kind):
    return [f"Coulomb's trial {n + 1}, torsion at {t:g} degrees, {kind}" for n, t in
            enumerate(SEPARATIONS)]  # fmt: skip


INVERSE_SQUARE = Dataset(
    "INVERSE_SQUARE",
    "The inverse square of the electric force: Coulomb's balance and the null tests of the shell",
    COULOMB_MEMOIR,
    [
        *(stated(label, t, DIMENSIONLESS, COULOMB_MEMOIR, note="degrees of torsion, as printed")
          for label, t in zip(_labels("as printed"), TORSIONS)),
        *scatter_estimated(
            _labels("scatter-estimated"), TORSIONS, DIMENSIONLESS,
            "the inverse square through the balance's chord and arm", _fitted(), 1,
            COULOMB_MEMOIR, note="degrees of torsion; sigma from the scatter of three trials",
        ),
        upper_limit("Cavendish's bound on |delta|", Quantity(1.0 / 50.0, DIMENSIONLESS), "",
                    DIMENSIONLESS, CAVENDISH, note="1/50, printed as a fraction"),
        upper_limit("Maxwell and MacAlister's bound on |delta|",
                    Quantity(1.0 / 21600.0, DIMENSIONLESS), "", DIMENSIONLESS, CAVENDISH,
                    note="1/21600, printed as a fraction"),
        upper_limit("Plimpton and Lawton's bound on |delta|", "2e-9", "", DIMENSIONLESS,
                    PLIMPTON_LAWTON),
        measured("Williams, Faller and Hill's delta", "2.7e-16", "3.1e-16", DIMENSIONLESS,
                 WILLIAMS_FALLER_HILL),
    ],  # fmt: skip
    note="delta is the excess of the force's exponent over 2, F ~ 1/r^(2 + delta). The bounds "
    "state no confidence; the 1971 figure's +- is read as one standard uncertainty.",
)
