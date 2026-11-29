"""Tier 14b.2: the hydrogen radial equation for any angular momentum l, in atomic units (A14b.5).

    u'' = [l (l + 1) / r^2 - 2 / r - 2 eps] u,   u(0) = 0,  u(r) -> 0 as r -> infinity,

with u = r R(r), lengths in bohr radii and energies in hartree. The Numerov step is that of radial.py with
f(r) = l (l + 1) / r^2 - 2 / r - 2 eps. It starts from the Frobenius series u = r^{l+1} (1 + c1 r + c2 r^2 + ...),
which gives c1 = -1 / (l + 1) and c2 = (-2 c1 - 2 eps) / (4 l + 6), with the terms beyond c2 of order h^3 at the
first two points. The recursion starts from the series at r = h and 2h, because for l >= 2 the product f u has no finite
limit at the origin that a one-sided start could use.

The level with n - l - 1 nodes is the n-th level with this l. Its energy is found by bisecting the node count of the
outward solution: the count rises by one when the energy passes the level (Sturm oscillation), so the bisection
converges to the level with no reference to its value. A level's labelled error is the difference between the runs
at h and h / 2 (A14b.5); the bisection width is far below it.

The degeneracy in l is the Schrodinger atom's: every level -1/(2 n^2) with n > l. Derivation:
docs/notes/tier_notes/tier14b.md, "The radial equation for l > 0".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

H = 0.005  # bohr: the grid step, as radial.py's (A14b.5)
R_MAX = 60.0  # bohr: the wall at which the decaying tail is set to zero, as radial.py's (A14b.5)
SCAN_LOW = -0.6  # hartree, below the ground state -1/2 (A14b.5)
SCAN_HIGH = -0.001  # hartree, above the highest level the tests use (A14b.5)
SCAN_STEP = 0.0025  # hartree, below the spacing of the levels n = 4 and 5, 0.0110 (A14b.5)
BISECT_WIDTH = 1e-12  # hartree, the bisection's stop (A14b.5)
MAX_N = 6  # the highest level the scan is trusted for (A14b.5)
WALL_PER_N = 25.0  # bohr per n: the box's wall, the tail at it below e^-25 for every level (A14b.5)
TAIL_LIMIT = 1e-9  # the density beyond the wall, as radial.py's (A14b.4)


class Level:
    """A hydrogen level: its energy (hartree), n, l, and the labelled error from the step (A14b.5)."""

    def __init__(self, n, l, value, estimate):
        self.n, self.l = n, l
        self.value = float(value)  # hartree, in atomic units
        self.estimate = estimate  # hartree: |E(h) - E(h/2)|, a labelled estimate

    def __repr__(self):
        return f"Level(n={self.n}, l={self.l}, eps={float(self.value):.9f} hartree)"


def _check(l):
    if not isinstance(l, int) or isinstance(l, bool) or l < 0:  # A14b.5: an integer l >= 0
        raise ValueError(f"the angular momentum l must be an integer of 0 or more, not {l!r} (A14b.5)")


def _check_level(n, l):
    _check(l)
    if not isinstance(n, int) or isinstance(n, bool) or n < l + 1:  # A14b.5: n > l, the bound states of the atom
        raise ValueError(f"a level needs n an integer above l (n = {n}, l = {l}, A14b.5)")


def _series(l, eps, h):
    """u at r = h and r = 2 h from the Frobenius series, with the first two terms beyond r^{l+1} (A14b.5)."""
    c1 = -1.0 / (l + 1)
    c2 = (-2.0 * c1 - 2.0 * eps) / (4.0 * l + 6.0)
    u1 = h ** (l + 1) * (1.0 + c1 * h + c2 * h * h)
    r2 = 2.0 * h
    u2 = r2 ** (l + 1) * (1.0 + c1 * r2 + c2 * r2 * r2)
    return u1, u2


def outward(l, eps, h=H, r_max=R_MAX):
    """The outward solution u_j = u(j h) for j = 0..N, from the series, by Numerov's recursion (A14b.5)."""
    _check(l)
    n = int(round(r_max / h))
    u = [0.0] * (n + 1)
    u[1], u[2] = _series(l, eps, h)
    h2 = h * h
    ll = l * (l + 1)

    def f(r):
        return ll / (r * r) - 2.0 / r - 2.0 * eps

    fprev = f(h)
    fcur = f(2.0 * h)
    for j in range(2, n):
        r_next = (j + 1) * h
        fnext = f(r_next)
        # Numerov: u_{j+1} (1 - h^2 f_{j+1} / 12) = 2 u_j (1 + 5 h^2 f_j / 12) - u_{j-1} (1 - h^2 f_{j-1} / 12)
        u[j + 1] = (2.0 * u[j] * (1.0 + 5.0 * h2 * fcur / 12.0) - u[j - 1] * (1.0 - h2 * fprev / 12.0)) / (
            1.0 - h2 * fnext / 12.0
        )
        fprev, fcur = fcur, fnext
    return u


def nodes(u):
    """The number of sign changes of u in its interior, the nodes of the solution (Sturm oscillation, A14b.5)."""
    count, last = 0, 0.0
    for value in u[1:-1]:
        if value == 0.0:
            continue
        if last != 0.0 and (value > 0.0) != (last > 0.0):
            count += 1
        last = value
    return count


def _energy_for_nodes(l, k, h, r_max, lo, hi):
    """The energy where the node count rises from k to k + 1, bisected on [lo, hi] (A14b.5). The count is
    non-decreasing in the energy, so the bisection keeps lo at k nodes or fewer and hi at k + 1 or more."""
    while hi - lo > BISECT_WIDTH:
        mid = 0.5 * (lo + hi)
        if nodes(outward(l, mid, h, r_max)) >= k + 1:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def _bracket(l, k, h, r_max):
    """The scan's interval over which the node count passes from k to k + 1 (A14b.5). Scanning from the bottom of
    the well up, the first grid point with k + 1 nodes ends the interval; its predecessor has k nodes or fewer."""
    steps = int(round((SCAN_HIGH - SCAN_LOW) / SCAN_STEP))
    previous = SCAN_LOW
    for i in range(1, steps + 1):
        eps = SCAN_LOW + i * SCAN_STEP
        if nodes(outward(l, eps, h, r_max)) >= k + 1:
            return previous, eps
        previous = eps
    raise ValueError(f"no level with {k} nodes and l = {l} in [{SCAN_LOW}, {SCAN_HIGH}] (A14b.5)")


def eigenvalue(n, l, h=H, r_max=None):
    """The level n of angular momentum l, its energy in hartree and the labelled error: the larger of the step's
    difference between the runs at h and h / 2, and the wall's tail exp(-kappa r_max), kappa = sqrt(-2 eps), which
    the box at r_max cuts (A14b.5). The wall is 25 n bohr unless given, so the tail is below e^-25 (A14b.5).
    Refused for n above MAX_N, where the scan's step no longer separates the levels (A14b.5)."""
    _check_level(n, l)
    if n > MAX_N:
        raise ValueError(f"the scan separates levels only up to n = {MAX_N} (A14b.5), not {n}")
    if r_max is None:
        r_max = WALL_PER_N * n  # bohr: the box grows with n, the wave's extent (A14b.5)
    k = n - l - 1
    lo, hi = _bracket(l, k, h, r_max)
    value = _energy_for_nodes(l, k, h, r_max, lo, hi)
    finer = _energy_for_nodes(l, k, 0.5 * h, r_max, lo, hi)
    kappa = (-2.0 * value) ** 0.5  # 1/bohr: the decay of the tail at the wall (A14b.5)
    if math.exp(-2.0 * kappa * r_max) > TAIL_LIMIT:  # A14b.4: the density beyond the wall, refused above 1e-9
        raise ValueError(f"the wall at {r_max} bohr cuts a tail above 1e-9 for n = {n}, l = {l} (A14b.4)")
    wall = math.exp(-kappa * r_max)
    return Level(n, l, value, max(abs(value - finer), wall))
