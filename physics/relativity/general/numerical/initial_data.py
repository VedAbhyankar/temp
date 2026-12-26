"""Starting data: a slice that satisfies the constraints, for black holes and fields.

York's conformal method on a conformally flat slice (gamma_ij = psi^4 delta_ij) with K = 0: the momentum constraint
becomes d_j Ahat^ij = 8 pi psi^10 S^i for Ahat^ij = psi^10 A^ij, and the Hamiltonian constraint
    lap psi + (1/8) Ahat_ij Ahat^ij psi^-7 + 2 pi psi^5 rho = 0.

1. Black holes (Bowen & York 1980): with S_i = 0, the momentum constraint is solved by a sum over holes of
       Ahat^ij = (3 / 2 r^2)(P^i n^j + P^j n^i - (delta^ij - n^i n^j) P.n) + (3 / r^3)(eps^kil S_l n_k n^j + eps^kjl S_l n_k n^i),
   with P the hole's linear momentum and S its spin (both read off at infinity), n the unit vector from the hole.
2. Punctures (Brandt & Bruegmann 1997): psi = 1 + sum m_i / (2 r_i) + u. The 1/r terms are harmonic away from the
   holes, so u solves the regular equation lap u = -(1/8) Ahat^2 psi^-7 - 2 pi psi^5 rho, finite at the punctures.
   With P = S = 0 and no matter, u = 0: Brill-Lindquist data (1963), an exact solution of the constraints.
3. Fields: the field's starting values with zero momentum density (time symmetry) make S_i = 0, and rho (from the
   field's own expression, action.py) depends on psi through the metric; Newton's method on the whole equation
   takes d rho / d psi by a difference quotient.

The ADM mass of Brill-Lindquist data is the sum of the bare masses (named below); with momenta it is read from
psi's fall-off, M = -(1/2 pi) times the flux of grad psi through a far sphere.
"""

TIER = (15, "d")  # the tier that introduced this module

import math


def brill_lindquist_psi(point, holes):
    """psi = 1 + sum m / (2 |x - x_i|) for holes [(m, (x, y, z))]."""
    return 1.0 + sum(m / (2.0 * math.dist(point, c)) for m, c in holes)


def brill_lindquist_adm_mass(holes):
    """The ADM mass of Brill-Lindquist data: the sum of the bare masses (the coefficient of 1/(2r) in psi)."""
    return sum(m for m, _ in holes)


def bowen_york(point, center, momentum, spin):
    """Ahat_ij of one hole at a point (flat indices), as a 3x3 list."""
    d = [point[k] - center[k] for k in range(3)]
    r = math.sqrt(sum(v * v for v in d))
    n = [v / r for v in d]
    Pn = sum(momentum[k] * n[k] for k in range(3))
    Sxn = [spin[1] * n[2] - spin[2] * n[1], spin[2] * n[0] - spin[0] * n[2], spin[0] * n[1] - spin[1] * n[0]]
    out = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            dij = 1.0 if i == j else 0.0
            out[i][j] = (1.5 / r ** 2 * (momentum[i] * n[j] + momentum[j] * n[i] - (dij - n[i] * n[j]) * Pn)
                         + 3.0 / r ** 3 * (Sxn[i] * n[j] + Sxn[j] * n[i]))
    return out
