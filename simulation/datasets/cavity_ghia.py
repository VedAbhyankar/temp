"""Ghia, Ghia and Shin (1982): the lid-driven cavity at Re = 100, the least u on the vertical centreline.

The paper's Table I gives u along the centreline x = 1/2 at 17 places of y, five decimals in u and four in y, in
units of the lid speed U and the side L. It prints no uncertainty: the figures are a multigrid solution on a 129 by
129 grid, and the record holds them as statements (A0.40), each comparison undecided by a measured sigma. The
least figure of the Re = 100 column, u = -0.21090 at y = 0.4531, is held here as recorded from memory of the table.
The paper was not opened (Crossref confirms the citation, title, journal, volume and pages only), so the two
figures are UNVERIFIED until the page is read (docs/notes/rigor/archive/tier13a_audit.md, Sprint 20, which also adds the other
16 places). The least count of the table is 1e-5 in u and 1e-4 in y, as the figures are printed.
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, stated

GHIA_TABLE_I = Source(
    "U. Ghia, K. N. Ghia and C. T. Shin, High-Re solutions for incompressible flow using the Navier-Stokes "
    "equations and a multigrid method, Journal of Computational Physics 48, 387-411 (1982), "
    "doi:10.1016/0021-9991(82)90058-4",
    where="Table I, the column Re = 100, the row y = 0.4531 (UNVERIFIED: recorded from memory of the table, the "
    "paper not opened; Crossref record confirmed 2026-10-12)",
    url="https://doi.org/10.1016/0021-9991(82)90058-4",
)

LEAST_COUNT_U = "0.00001"  # the table's last printed digit in u / U
LEAST_COUNT_Y = "0.0001"  # the table's last printed digit in y / L
LEAST_U = "Ghia 1982: least u on x = 1/2 at Re = 100, in units of U"
LEAST_U_PLACE = "Ghia 1982: the y of that u, in units of L"

GHIA_1982 = Dataset(
    "GHIA_1982",
    "The lid-driven cavity at Re = 100: Ghia, Ghia and Shin's least centreline u, in units of U and L",
    GHIA_TABLE_I,
    [
        stated(LEAST_U, "-0.21090", DIMENSIONLESS, GHIA_TABLE_I,
               "UNVERIFIED; printed to five decimals, least count 1e-5; no uncertainty printed."),
        stated(LEAST_U_PLACE, "0.4531", DIMENSIONLESS, GHIA_TABLE_I,
               "UNVERIFIED; printed to four decimals, least count 1e-4; a place of the table; the "
               "profile's own minimum may lie between places."),
    ],
    note="A computed reference from a 129 by 129 multigrid solution, its error unstated by the "
    "source. Both figures UNVERIFIED (recorded from memory of Table I); Sprint 20 of docs/notes/rigor/archive/tier13a_audit.md "
    "reads the page and adds the column's 17 places.",
)


def least_u():
    """Ghia's least centreline u at Re = 100, in units of U, as a float for the float comparison of the cavity."""
    return GHIA_1982[LEAST_U].value.value


def least_u_place():
    """The y of Ghia's least centreline u at Re = 100, in units of L."""
    return GHIA_1982[LEAST_U_PLACE].value.value
