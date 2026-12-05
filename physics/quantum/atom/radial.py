"""The hydrogen radial equation for l = 0 in atomic units, by Numerov's method with shooting.

    u'' = [-2/r - 2 eps] u,   u(0) = 0,  u(r) -> 0 as r -> infinity,

with u = r R(r), lengths in bohr radii and energies in hartree (the constants module converts
to eV). The Numerov step, with f(r) = -2/r - 2 eps, is

    u_{j+1} (1 - h^2 f_{j+1} / 12) = 2 u_j (1 + 5 h^2 f_j / 12) - u_{j-1} (1 - h^2 f_{j-1} / 12),

with local error O(h^6) and global error O(h^4). The start u_1 = h - h^2 + (1 - eps) h^3 / 3
is the Frobenius series u = r - r^2 + (1 - eps) r^3 / 3 + ..., from u'' = -2u/r - 2 eps u,
with error O(h^4).

The first step, j = 1, needs u_0 (1 - h^2 f_0 / 12) with u_0 = 0 and f_0 infinite: the product's
limit is u_0 - (h^2 / 12) (f u)_0, and (f u)_0 = u''(0) = -2 from the Frobenius series, so the term
is 2 h^2 / 12. Without it the method falls to order 2 (docs/notes/rigor/archive/tier14b_audit.md, D1).

Bracket: the scan's interval [a, b] over which the float sign of u(r_max) changes, at h = H with a
wall at r_max. It is no proven enclosure (audit D2): the signs are floats with no rounding bound,
the root it brackets is the discrete problem's with the wall (the radial equation on the half
line has its own, a little apart), and the returned value is the root at H / 2. The level's label is read from the nodes
(Sturm oscillation): the level with n - 1 nodes is the n-th, so the interval's ends have n - 1
and n nodes. The value and its declared error (the bisection width and the difference of the
runs at h and h/2) are a labelled estimate (Eigen.estimate).

Derivation: docs/notes/tier_notes/tier14b.md, "The radial equation" and "Shooting and its error".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from physics.quantum.atom.constants import FINE_STRUCTURE

H = 0.005  # bohr, the grid step; the finer run uses H / 2
R_MAX = 60.0  # bohr; the decaying tail at r_max is e^{-sqrt(-2 eps) r_max}, negligible here
SCAN_LOW = -0.6  # hartree, below the ground state -1/2
SCAN_HIGH = -0.015  # hartree, between the fifth level -1/50 and the sixth -1/72
SCAN_STEP = 0.005  # hartree, below the spacing of the fourth and fifth levels, 0.011
BISECT_WIDTH = 1e-11  # hartree, the bisection's stop
NON_RELATIVISTIC_SPEED = 0.01  # v / c, A14b.1: a 1 per cent speed, (v/c)^2 = 1e-4 of a level
TAIL_LIMIT = 1e-9  # the boundary's tail relative to the wave's scale, A14b.4

class Eigen:
    """An eigenvalue: its value and its declared error, in hartree, a labelled estimate; the scan's
    interval the float sign changed in, no proven enclosure (see the module's note); the level
    (the count of nodes of its wave function plus one)."""

    __slots__ = ("value", "error", "bracket", "label")
    estimate = (
        "estimate computed in floats: the value is the root at h = H/2 with a wall at r_max, its error the "
        "bisection width plus the difference from h = H; no proven range"
    )

    def __init__(self, value, error, bracket, label):
        self.value = value
        self.error = error
        self.bracket = bracket
        self.label = label


def outward(eps, h, r_max):
    """u_j at r_j = j h, j = 0 .. N, outward from the origin, unnormalised."""
    last = int(round(r_max / h))
    a = h * h / 12.0
    u = [0.0] * (last + 1)
    u[1] = h - h * h + (1.0 - eps) * h**3 / 3.0  # Frobenius start, error O(h^4)
    # f = -2/r - 2 eps: the Coulomb pull of a point proton at the origin, infinitely heavy (A14b.2),
    # and no spin or fine-structure term (A14b.3); the kinetic term is p^2 / 2m (A14b.1)
    f_j = -2.0 / h - 2.0 * eps
    f_prev = 0.0  # f_0 is infinite at r = 0; the j = 1 term is taken by its limit below
    for j in range(1, last):
        f_next = -2.0 / ((j + 1) * h) - 2.0 * eps
        # j = 1: u_0 (1 - a f_0) is the limit u_0 - a (f u)_0 = 0 - a u''(0) = 2 a (the Frobenius series)
        earlier = u[j - 1] * (1.0 - a * f_prev) if j > 1 else 2.0 * a
        u[j + 1] = (2.0 * u[j] * (1.0 + 5.0 * a * f_j) - earlier) / (1.0 - a * f_next)
        f_prev, f_j = f_j, f_next
    return u


def inward(eps, h, r_max):
    """u_j at r_j = j h, inward from r_max along the decaying solution (the stable direction
    for the bound tail), unnormalised; index j as in outward."""
    last = int(round(r_max / h))
    a = h * h / 12.0
    u = [0.0] * (last + 1)
    u[last - 1] = 1e-20  # the decaying tail's start; the scale is set by the matching
    f_cur = -2.0 / (last * h) - 2.0 * eps  # f_{j+1} while computing u_j, at j = last - 1
    f_mid = -2.0 / ((last - 1) * h) - 2.0 * eps  # f_j
    for j in range(last - 1, 1, -1):
        f_low = -2.0 / ((j - 1) * h) - 2.0 * eps  # f_{j-1}
        later = u[j + 1] * (1.0 - a * f_cur) if j + 1 < last else 0.0
        u[j - 1] = (2.0 * u[j] * (1.0 + 5.0 * a * f_mid) - later) / (1.0 - a * f_low)
        f_cur, f_mid = f_mid, f_low
    return u


def value_at_boundary(eps, h=H, r_max=R_MAX):
    """u(r_max) at energy eps: its sign labels the bracket (Sturm), its zero is an eigenvalue."""
    return outward(eps, h, r_max)[-1]


def nodes(u):
    """The number of sign changes of u between the origin and the boundary."""
    count = 0
    prev = 0.0
    for x in u[1:]:
        if x != 0.0:
            if prev != 0.0 and x * prev < 0.0:
                count += 1
            prev = x
    return count


def _sign(x):
    return (x > 0.0) - (x < 0.0)


def bracket(level, h=H, r_max=R_MAX):
    """(a, b) with u(r_max) changing sign between a and b, and the nodes showing that the
    eigenvalue there is the level-th (its ends have level - 1 and level nodes)."""
    e_a = SCAN_LOW
    s_a = _sign(value_at_boundary(e_a, h, r_max))
    while e_a < SCAN_HIGH:
        e_b = e_a + SCAN_STEP
        s_b = _sign(value_at_boundary(e_b, h, r_max))
        if s_b != s_a and s_b != 0 and s_a != 0:
            n_a = nodes(outward(e_a, h, r_max))
            n_b = nodes(outward(e_b, h, r_max))
            if n_a == level - 1 and n_b == level:
                return e_a, e_b
            if n_b >= level:
                raise ValueError(f"the scan passed level {level} with nodes {n_a}, {n_b}")
        e_a, s_a = e_b, s_b
    raise ValueError(f"no bracket for level {level} between {SCAN_LOW} and {SCAN_HIGH}")


def _bisect(a, b, h, r_max):
    """The zero of u(r_max) in [a, b] by bisection on its sign: (midpoint, final width)."""
    s_a = _sign(value_at_boundary(a, h, r_max))
    while b - a > BISECT_WIDTH:
        mid = 0.5 * (a + b)
        s_m = _sign(value_at_boundary(mid, h, r_max))
        if s_m == s_a:
            a = mid
        else:
            b = mid
    return 0.5 * (a + b), b - a


def require_non_relativistic(level):
    """Refuse a level whose electron moves faster than NON_RELATIVISTIC_SPEED of light. In the
    Schrodinger levels v / c = alpha / n (atomic units: v = 1 / n), so the check is alpha / n
    against the limit (A14b.1)."""
    speed = FINE_STRUCTURE / level  # v / c = alpha / n, A14b.1
    if speed > NON_RELATIVISTIC_SPEED:
        raise ValueError(
            f"level {level} moves at v/c = {speed:.4g}, above {NON_RELATIVISTIC_SPEED} (A14b.1)"
        )


def check_boundary(eps, r_max):
    """Refuse a grid whose outer boundary leaves a tail above TAIL_LIMIT: the bound state beyond
    r_max is taken as zero, and its size there is exp(-2 kappa r_max), kappa = sqrt(-2 eps)
    (A14b.4)."""
    kappa = (-2.0 * eps) ** 0.5
    tail = math.exp(-2.0 * kappa * r_max)  # the tail's size at the boundary, A14b.4
    if tail > TAIL_LIMIT:
        raise ValueError(f"the boundary at {r_max} bohr leaves a tail {tail:.2e} (A14b.4)")


def eigenvalue(level):
    """The level-th eigenvalue in hartree, with its declared error: the bracket's width plus
    the difference of the runs at h and h/2 (an estimate of the finer run's error)."""
    require_non_relativistic(level)  # A14b.1
    r_max = max(R_MAX, 10.0 * level * level)  # the level's orbit reaches about 2 n^2 / |eps| ~ 4 n^2
    check_boundary(-1.0 / (2.0 * level * level), r_max)  # A14b.4
    a, b = bracket(level, H, r_max)
    coarse, _ = _bisect(a, b, H, r_max)
    fine, width_fine = _bisect(a, b, H / 2.0, r_max)
    error = width_fine + abs(fine - coarse)
    return Eigen(fine, error, (a, b), level)


def expectation_radius(eps, h=H, r_max=R_MAX, r_match=5.0):
    """<r> in bohr radii for the eigenfunction at eps (an eigenvalue), normalised by the trapezoid
    rule. The outward solution is matched to the inward one at r_match, which keeps the growing
    tail out of the normalisation."""
    out = outward(eps, h, r_max)
    inn = inward(eps, h, r_max)
    m = int(round(r_match / h))
    scale = out[m] / inn[m]
    psi = [out[j] if j <= m else scale * inn[j] for j in range(len(out))]
    norm = sum(x * x for x in psi) * h
    first = sum(x * x * j * h for j, x in enumerate(psi)) * h  # the integrand u^2 r
    return first / norm
