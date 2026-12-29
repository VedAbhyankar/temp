"""The electron's charge and its charge over its mass, as measured (docs/guides/data.md).

Millikan's figure is printed in electrostatic units; it is converted in code at the exact
1 C = 2 997 924 580 esu (c in cm/s over ten). Thomson's tables of 1897 are unread and stay out
(docs/project/sources/TO_READ.md); CODATA's e/m_e stands beside the run in their place.
"""

from mathematics.core.quantity import Dimension, decimal
from simulation.epistemic.data import Dataset, Source, measured

COULOMB = Dimension(time=1, current=1)
COULOMB_PER_KILOGRAM = Dimension(time=1, current=1, mass=-1)
ESU_PER_COULOMB = decimal("2997924580", Dimension())  # exact: c in cm/s, over ten

MILLIKAN = Source(
    "R. A. Millikan, 'On the elementary electrical charge and the Avogadro constant', Physical "
    "Review (2) 2, 109-143 (1913)",
    where="p. 140, e = 4.774 +- .009 x 10^-10, four maxima of 0.1 per cent added in quadrature; "
    "p. 143, Table XXI, its errors 'estimated limits of uncertainty', larger than probable "
    "errors. Read from the OCR of the Internet Archive scan "
    "sim_physical-review_1913-08_2_2 (2026-10-08)",
    url="https://doi.org/10.1103/PhysRev.2.109",
)
CODATA_2018 = Source(
    "E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, 'CODATA recommended values of the "
    "fundamental physical constants: 2018', Reviews of Modern Physics 93, 025010 (2021)",
    where="the extensive listing of 2018 values, page 2 (electron charge to mass quotient)",
    url="https://physics.nist.gov/cuu/pdf/all_2018.pdf",
)


def _coulombs(esu_text):
    """A figure in units of 10^-10 esu, as Millikan prints it, in coulombs."""
    return decimal(esu_text, COULOMB) * 1e-10 / ESU_PER_COULOMB


ELECTRON = Dataset(
    "ELECTRON",
    "The electron's charge by Millikan's drops, and its charge over its mass",
    MILLIKAN,
    [
        measured("Millikan's e, in esu", "4.774e-10", "0.009e-10", Dimension(), MILLIKAN,
                 kind="maximum", note="electrostatic units, as printed; the +- is his limit "
                 "of uncertainty (p. 143), read as a maximum a, sigma = a/sqrt(3)"),
        measured("Millikan's e", f"{_coulombs('4.774').value:.6e}",
                 f"{_coulombs('0.009').value:.3e}", COULOMB, MILLIKAN, kind="maximum",
                 note="converted at 1 C = 2 997 924 580 esu"),
        measured("e over m_e", "-1.75882001076e11", "0.00000000053e11", COULOMB_PER_KILOGRAM,
                 CODATA_2018),
    ],  # fmt: skip
    note="The SI fixes e = 1.602176634 x 10^-19 C exactly since 2019.",
)
