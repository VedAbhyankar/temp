"""Tier 14b.5: the hydrogen molecular ion H2+ by a linear combination of two 1s orbitals (LCAO), in atomic units.

Two protons at separation R (bohr) share one electron. The basis is the two 1s orbitals of the atom, each of exponent 1,

    phi_a = e^{-r_a} / sqrt(pi),   phi_b = e^{-r_b} / sqrt(pi),

and the trial state is the symmetric (gerade) combination psi = (phi_a + phi_b) / sqrt(2 (1 + S)). The one-electron Hamiltonian
is H = -nabla^2/2 - 1/r_a - 1/r_b, and the total energy adds the proton repulsion 1/R. The integrals, in closed form, are

    S = <a|b>            = e^{-R} (1 + R + R^2/3)                    (overlap)
    J = <a|1/r_b|a>      = 1/R - e^{-2R} (1 + 1/R)                    (Coulomb)
    K = <a|1/r_a|b>      = (1 + R) e^{-R}                             (exchange)

Derivation of K. Elliptic coordinates mu = (r_a + r_b)/R in [1, inf), nu = (r_a - r_b)/R in [-1, 1], with volume element
(R^3/8)(mu^2 - nu^2) dmu dnu dphi, give r_a = R(mu + nu)/2 and phi_a phi_b = e^{-R mu}/pi. Then
K = int (e^{-R mu}/pi)(2/(R(mu + nu))) (R^3/8)(mu^2 - nu^2) 2 pi dmu dnu = (R^2/2) int int e^{-R mu} (mu - nu) dmu dnu,
and the integral over nu in [-1, 1] of (mu - nu) is 2 mu, so K = R^2 int_1^inf mu e^{-R mu} dmu = (1 + R) e^{-R}.
Derivation of S is the same with the integrand e^{-R mu}(mu^2 - nu^2): the factor (1/pi)(2 pi) = 2 and R^3/8 give
S = (R^3/4) int_1^inf e^{-R mu} int_{-1}^{1} (mu^2 - nu^2) dnu dmu = (R^3/2) int_1^inf (mu^2 - 1/3) e^{-R mu} dmu, and the
elementary integrals int_1^inf mu^2 e^{-R mu} dmu = e^{-R}(1/R + 2/R^2 + 2/R^3) and int_1^inf e^{-R mu} dmu = e^{-R}/R give
S = e^{-R}(1 + R + R^2/3). The J formula is checked, with S and K, against a direct quadrature in tests/test_tier14b_h2plus.py.

The Hamiltonian elements, with (T - 1/r_a) phi_a = -phi_a / 2 (the 1s orbital's eigen-equation),

    H_aa = <a|H|a> = -1/2 - J,         H_ab = <a|H|b> = -S/2 - K,

so the gerade energy is E_el(R) = (H_aa + H_ab) / (1 + S), and the total is E(R) = E_el(R) + 1/R. As R -> inf, S, J and K go to
zero and E -> -1/2 hartree, the energy of the separated hydrogen atom and proton: the dissociation energy is
D_e = -1/2 - E(R_e), in hartree (the LCAO's model error with respect to the exact curve is A14b.12).

The minimum is found by golden-section search on [R_LOW, R_HIGH], with the bracket checked to contain one minimum. Its
stopping width TOL_R is a passage from the continuous minimum to the search (A14b.12): the energy's error there is at most
the square of the width times the curvature, so with TOL_R = 1e-9 bohr the energy error is below 1e-17 hartree.

Derivation: docs/notes/tier_notes/tier14b.md, "H2+ by a linear combination of two 1s orbitals".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

R_LOW = 0.5  # bohr: the search's lower end, where E(R) is above the minimum (A14b.12)
R_HIGH = 8.0  # bohr: the search's upper end, where E(R) is above -1/2 by the repulsion of the separated atoms (A14b.12)
TOL_R = 1e-9  # bohr: the golden-section stopping width (A14b.12)
GOLDEN = (math.sqrt(5.0) - 1.0) / 2.0


def _check_separation(R):
    """Refuse a separation that is not a positive number of bohr (A14b.12)."""
    if not isinstance(R, (int, float)) or isinstance(R, bool) or not R > 0.0:
        raise ValueError(f"the separation R is a positive number of bohr, not {R!r} (A14b.12)")


def overlap(R):
    """S(R) = <a|b> = e^{-R} (1 + R + R^2/3), dimensionless (A14b.12)."""
    _check_separation(R)
    return math.exp(-R) * (1.0 + R + R * R / 3.0)


def coulomb(R):
    """J(R) = <a|1/r_b|a> = 1/R - e^{-2R} (1 + 1/R), hartree (A14b.12)."""
    _check_separation(R)
    return 1.0 / R - math.exp(-2.0 * R) * (1.0 + 1.0 / R)


def exchange(R):
    """K(R) = <a|1/r_a|b> = (1 + R) e^{-R}, hartree (A14b.12)."""
    _check_separation(R)
    return (1.0 + R) * math.exp(-R)


def electronic(R):
    """E_el(R) = (H_aa + H_ab) / (1 + S), the gerade state's electronic energy, hartree (A14b.12)."""
    _check_separation(R)
    s = overlap(R)
    h_aa = -0.5 - coulomb(R)
    h_ab = -0.5 * s - exchange(R)
    return (h_aa + h_ab) / (1.0 + s)


def total(R):
    """E(R) = E_el(R) + 1/R: the energy of the ion with its two protons at R, hartree (A14b.12)."""
    return electronic(R) + 1.0 / R


def minimum(low=R_LOW, high=R_HIGH, tol=TOL_R):
    """The separation R_e and the energy E(R_e) by golden-section search on [low, high] (A14b.12).

    The search keeps the interval that holds the smaller interior value; the minimum is unique on the bracket (E(R) falls
    and then rises: its derivative has one zero there, checked by the sign at both ends). Returns (R_e, E_e).
    """
    middle = 0.5 * (low + high)
    if not (total(low) > total(middle) and total(high) > total(middle)):
        raise ValueError("the bracket does not hold the minimum of E(R): its ends must lie above its middle (A14b.12)")
    a, b = low, high
    c = b - GOLDEN * (b - a)
    d = a + GOLDEN * (b - a)
    fc, fd = total(c), total(d)
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - GOLDEN * (b - a)
            fc = total(c)
        else:
            a, c, fc = c, d, fd
            d = a + GOLDEN * (b - a)
            fd = total(d)
    r_e = 0.5 * (a + b)
    return r_e, total(r_e)


def dissociation_energy(R):
    """D_e(R) = -1/2 - E(R), the energy the ion gains over the separated atom and proton, in hartree (A14b.12)."""
    return -0.5 - total(R)
