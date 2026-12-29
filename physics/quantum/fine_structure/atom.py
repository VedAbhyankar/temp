"""A hydrogen-like atom of nuclear charge Z in a world whose fine-structure constant may be bent (A16b.4, A16b.5):
Bohr's levels and Dirac's, and the fine-structure splitting, all as functions of Z alpha.

Bohr (1913), from Schrodinger's equation in V = -Z alpha hbar c / r:

    E_n - m c^2 = -m c^2 (Z alpha)^2 / (2 n^2).

Dirac (1928; Sommerfeld's formula of 1916), exact in Z alpha for a point nucleus (dirac.py with alpha -> Z alpha):

    E_nj = m c^2 [1 + (Z alpha / (n - delta + sqrt(delta^2 - (Z alpha)^2)))^2]^(-1/2),   delta = j + 1/2.

The root sqrt(delta^2 - (Z alpha)^2) is real only while Z alpha < delta. For j = 1/2 the ground state is
E_1 = m c^2 sqrt(1 - (Z alpha)^2), which falls to zero at Z alpha = 1; past it the point-nucleus Dirac equation has no
bound state of j = 1/2 (the potential is too strong for the s states: the "fall to the centre"; Berestetskii, Lifshitz
and Pitaevskii, Quantum Electrodynamics, 2nd ed., 1982, section 36). A level is refused there (A16b.5). A nucleus of
finite size moves the limit to Z alpha near 1.24, where the ground state reaches -m c^2 and the vacuum sparks pairs
(Pomeranchuk and Smorodinsky 1945; Greiner, Muller and Rafelski 1985), outside this model.

The expansion of Dirac's levels in (Z alpha)^2 is Bohr's levels plus the fine structure; its parameter is (v/c)^2 of
the ground state's electron, v = Z alpha c: the tree's edge from quantum mechanics to the Core Theory (V_OVER_C).

Every value is a binary64 estimate from nominal values (as dirac.py's); m c^2 is the unit of energy here.
"""

TIER = (16, "b")  # the tier that introduced this module

import math

from mathematics.core.enforcement import PRECONDITION, enforce
from physics.quantum.fine_structure.constants import ALPHA
from physics.quantum.fine_structure.dirac import check_levels

MEASURED_ALPHA = ALPHA  # CODATA 2018, the value where no world bends it (A16b.4)


def checked_alpha(alpha):
    """alpha above zero and below 1 / 0: a world's own fine-structure constant (A16b.4)."""
    enforce("A16b.4", isinstance(alpha, float) and math.isfinite(alpha) and alpha > 0.0,
            f"the fine-structure constant is a number above zero, not {alpha!r}", ValueError,
            lift=PRECONDITION)  # A16b.4
    return alpha


def bohr_level(n, z, alpha):
    """(E_n - m c^2) / m c^2 = -(Z alpha)^2 / (2 n^2): Schrodinger's level, no fine structure (A16b.4)."""
    enforce("A16b.2", n >= 1 and z >= 1, f"a level has n >= 1 and Z >= 1 (got n = {n}, Z = {z})", ValueError,
            lift=PRECONDITION)  # A16b.2
    za = z * checked_alpha(alpha)
    return -za * za / (2.0 * n * n)


def dirac_level(n, j, z, alpha):
    """(E_nj - m c^2) / m c^2, exact in Z alpha for a point nucleus; refused where Z alpha >= j + 1/2 (A16b.5)."""
    delta = check_levels(n, j)
    za = z * checked_alpha(alpha)
    enforce("A16b.5", za < delta, f"no Dirac level n = {n}, j = {j} at Z alpha = {za:.6g}: sqrt(delta^2 - (Z alpha)^2) "
            f"needs Z alpha below j + 1/2 = {delta:g} (a point nucleus)", ArithmeticError)  # A16b.5
    root = math.sqrt(delta * delta - za * za)
    x = (za / (n - delta + root)) ** 2
    s = math.sqrt(1.0 + x)
    return -x / (s * (1.0 + s))


def ground_over_rest(z, alpha):
    """E_1 / m c^2 = sqrt(1 - (Z alpha)^2), the Dirac ground state's energy over the rest energy (A16b.5)."""
    return 1.0 + dirac_level(1, 0.5, z, alpha)


def splitting(n, z, alpha):
    """(E(n, 3/2) - E(n, 1/2)) / m c^2, the fine-structure doublet of n >= 2 (A16b.2, A16b.5)."""
    return dirac_level(n, 1.5, z, alpha) - dirac_level(n, 0.5, z, alpha)


def splitting_leading(n, z, alpha):
    """The doublet's leading term, (Z alpha)^4 / (2 n^3) (1/1 - 1/2) = (Z alpha)^4 / (4 n^3): its first omitted term is
    of relative order (Z alpha)^2."""
    za = z * checked_alpha(alpha)
    return za ** 4 / (4.0 * n ** 3)


def ladder(z, alpha, n_max):
    """[(n, j, Bohr, Dirac or None)] for n = 1 .. n_max and each j: Dirac's level, or None where it is refused
    (A16b.5)."""
    rows = []
    for n in range(1, n_max + 1):
        for k in range(n):
            j = k + 0.5
            try:
                level = dirac_level(n, j, z, alpha)
            except ArithmeticError:  # A16b.5: refused past Z alpha = j + 1/2
                level = None
            rows.append((n, j, bohr_level(n, z, alpha), level))
    return rows
