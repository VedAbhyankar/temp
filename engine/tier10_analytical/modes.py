"""Equilibria and normal modes: where a system can rest, and how it swings about the place.

A system at rest has q_dot = 0, and there L is L0(q) = L(q, 0, t) = -U_eff(q): U itself
where the places do not depend on t, U less the centrifugal energy in turning coordinates.
An equilibrium solves dL0/dq = 0. Newton's method finds it in floats; Krawczyk's test
proves one zero of the gradient in a box about it, unique there (A10.8).

About an equilibrium q0, with x = q - q0 small, L is 1/2 x_dot^T M x_dot - 1/2 x^T K x to
second order, M the mass matrix at q0 and K = -d2L0/dq2 there. The Euler-Lagrange
equations are M x_ddot = -K x, and x = a cos(omega t) solves them where
    det(K - omega^2 M) = 0.
Each root lambda = omega^2 is found in floats, then proven: the determinant, worked in
quantities at the two ends of a narrow bracket, has surely opposite signs there, so a
root lies between (the intermediate value theorem). A root below zero is an unstable
direction, growing as exp(sqrt(-lambda) t). The double pendulum's two roots are
(2 -+ sqrt 2) g / L; the triple pendulum's are lambda g / L with lambda the roots of
lambda^3 - 9 lambda^2 + 18 lambda - 6 = 0. Both are the uniform field's: in the planet's
real pull (A5.27) g falls off with height and the pull converges on the planet's centre,
which moves each root by a share of order L / R, 1.6 x 10^-7 for 1 m links on the Earth,
and the proven brackets see it. A root of even multiplicity changes no sign
and is not proven here; the step refuses it by name.

Derivation: docs/tier_notes/tier10.md, "Equilibria and normal modes".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier0_kinematics_scalar.quantity import sqrt as root
from engine.tier10_analytical import linear
from engine.tier10_analytical.krawczyk import inflated_krawczyk
from engine.tier10_analytical.numbers import is_proven, new_tag, seeded, slope

SCAN = 4000  # points the float determinant is sampled at to find its sign changes
BRACKETS = tuple(1e-12 * 3.0**k for k in range(16))  # a root's bracket, as a share of it, widened
NEWTON_LIMIT = 50  # iterations before an equilibrium's search is refused


class Mode:
    """One normal mode: lambda = omega^2 with its proven range, its frequency (None where
    lambda may be negative), its shape (floats, the first nonzero component 1), stable."""

    __slots__ = ("squared", "frequency", "growth", "shape", "stable")

    def __init__(self, squared, shape):
        self.squared, self.shape = squared, shape
        self.stable = squared.lower > 0.0
        self.frequency = _sqrt_range(squared) if self.stable else None
        self.growth = _sqrt_range(-squared) if squared.upper < 0.0 else None

    def period(self):
        """2 pi / omega, the mode's period, with its range."""
        return 2.0 * math.pi / self.frequency

    def __repr__(self):
        if self.stable:
            return f"Mode(omega = {self.frequency}, shape {self.shape})"
        return f"Mode(unstable, lambda = {self.squared}, shape {self.shape})"


def rest_lagrangian(system, q, t):
    """L0(q) = L(q, 0, t) = -U_eff(q): L of the system held still at q."""
    rest = system._zero_velocities(q, is_proven(q))
    return system.lagrangian(q, rest, t)


def gradient(system, q, t=0.0):
    """dL0/dq_i, one seed each (A10.2): zero at an equilibrium."""
    proven = is_proven(q)
    found = []
    for i in range(len(q)):
        tag = new_tag(proven)
        qs = list(q)
        qs[i] = seeded(qs[i], _unit(proven), tag)
        found.append(slope(rest_lagrangian(system, qs, t), tag, _per(q[i])))
    return found


def stiffness(system, q, t=0.0):
    """K = -d2L0/dq2, by two nested seeds per entry (A10.2): the Hessian of U_eff."""
    proven = is_proven(q)
    n = len(q)
    k = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            inner, outer = new_tag(proven), new_tag(proven)
            qs = list(q)
            qs[i] = seeded(qs[i], _unit(proven), inner)
            qs[j] = seeded(qs[j], _unit(proven), outer)
            value = rest_lagrangian(system, qs, t)
            k[i][j] = k[j][i] = -slope(slope(value, outer, _per(q[j])), inner, _per(q[i]))
    return k


def equilibrium(system, guess, t=0.0):
    """An equilibrium near `guess` (floats), found by Newton's method on dL0/dq = 0 and
    proven by Krawczyk's test (A10.8): a list of quantities, each the range in which the
    one equilibrium of that box lies, in the coordinates' dimensions. Raises ValueError
    where Newton's method does not settle or the box is not proven."""
    q = [float(x) for x in guess]
    for _ in range(NEWTON_LIMIT):
        g = gradient(system, q, t)
        k = stiffness(system, q, t)
        step = linear.general_solve(k, g)  # K dq = dL0/dq, as dL0/dq + (-K) dq = 0
        q = [x + s for x, s in zip(q, step)]
        if max(abs(s) for s in step) <= 1e-15 * max(1.0, max(abs(x) for x in q)):
            break
    else:
        raise ValueError(f"no equilibrium settled near {guess} in {NEWTON_LIMIT} steps (A10.8)")
    dims = system.coordinates.dimensions
    t_proven = Quantity(float(t), SECOND)

    def residual(x):
        return [_bare(g) for g in gradient(system, _dressed(x, dims), t_proven)]

    def jacobian(x):
        return [[_bare(-e) for e in row] for row in stiffness(system, _dressed(x, dims), t_proven)]

    radius = [1e-12 * max(1.0, abs(x)) for x in q]
    box = inflated_krawczyk(residual, jacobian, q, radius)
    if box is None:  # A10.8: nothing proven, so no equilibrium is claimed
        raise ValueError(f"the equilibrium near {q} is not proven by Krawczyk's test (A10.8)")
    return [Quantity(b.value, d, b.radius) for b, d in zip(box, dims)]


def normal_modes(system, at, t=0.0):
    """The normal modes about the equilibrium `at` (quantities, or floats taken as exact),
    each root of det(K - lambda M) = 0 proven in a bracket, lowest lambda first."""
    dims = system.coordinates.dimensions
    q = [x if isinstance(x, Quantity) else Quantity(float(x), d) for x, d in zip(at, dims)]
    t_proven = t if isinstance(t, Quantity) else Quantity(float(t), SECOND)
    k = stiffness(system, q, t_proven)
    m, _ = system.mass_and_offset(q, t_proven)
    unit = Quantity(1.0, DIMENSIONLESS / SECOND**2)
    k_float = [[e.value for e in row] for row in k]
    m_float = [[e.value for e in row] for row in m]
    roots = _float_roots(k_float, m_float)
    modes = []
    for root in roots:
        squared = _proven_root(k, m, root, unit)
        modes.append(Mode(squared, _shape(k_float, m_float, root)))
    return modes


def characteristic(k, m, lam):
    """det(K - lambda M) by cofactors, in either arithmetic."""
    n = len(k)
    return _det([[k[i][j] - lam * m[i][j] for j in range(n)] for i in range(n)])


# --- helpers --------------------------------------------------------------------------------


def _float_roots(k, m):
    """The roots of det(K - lambda M) in floats: every one lies within the largest row sum
    of |M^-1 K|, sampled for sign changes and each change bisected."""
    n = len(k)
    if n > 3:
        raise ValueError("normal modes are found for one, two or three coordinates")
    inverse = linear.inverse(m)
    a = [
        [compensated_sum(inverse[i][r] * k[r][j] for r in range(n)) for j in range(n)]
        for i in range(n)
    ]
    bound = 1.01 * max(compensated_sum(abs(e) for e in row) for row in a) + 1e-300
    grid = [-bound + 2.0 * bound * s / SCAN for s in range(SCAN + 1)]
    values = [characteristic(k, m, x) for x in grid]
    roots = []
    for x0, x1, f0, f1 in zip(grid, grid[1:], values, values[1:]):
        if f0 == 0.0:
            roots.append(x0)
        elif f0 * f1 < 0.0:
            lo, hi, flo = x0, x1, f0
            for _ in range(200):
                mid = 0.5 * (lo + hi)
                if mid in (lo, hi):
                    break
                fm = characteristic(k, m, mid)
                if (fm < 0.0) == (flo < 0.0):
                    lo, flo = mid, fm
                else:
                    hi = mid
            roots.append(0.5 * (lo + hi))
    if len(roots) != n:  # a root of even multiplicity changes no sign
        raise ValueError(
            f"det(K - lambda M) changes sign {len(roots)} times, not {n}: a repeated root is "
            "not proven by a sign change"
        )
    return roots


def _proven_root(k, m, root, unit):
    """A bracket about `root` at whose ends det(K - lambda M) has surely opposite signs."""
    for share in BRACKETS:
        half = share * max(abs(root), 1e-300)
        lo, hi = root - half, root + half
        f_lo = characteristic(k, m, Quantity(lo) * unit)
        f_hi = characteristic(k, m, Quantity(hi) * unit)
        if (f_lo.lower > 0.0 and f_hi.upper < 0.0) or (f_lo.upper < 0.0 and f_hi.lower > 0.0):
            return Quantity(0.5 * (lo + hi), unit.dimension, 0.5 * (hi - lo))
    raise ValueError(f"the root near lambda = {root} is not proven by a change of sign")


def _shape(k, m, root):
    """A null vector of K - lambda M, its largest-pivot component set to 1."""
    n = len(k)
    if n == 1:
        return [1.0]
    a = [[k[i][j] - root * m[i][j] for j in range(n)] for i in range(n)]
    best = None
    for free in range(n):
        rows = [r for r in range(n)]
        for drop in range(n):
            kept = [r for r in rows if r != drop]
            sub = [[a[r][c] for c in range(n) if c != free] for r in kept]
            det = _det(sub)
            if best is None or abs(det) > abs(best[0]):
                best = (det, free, kept)
    _, free, kept = best
    sub = [[a[r][c] for c in range(n) if c != free] for r in kept]
    right = [-a[r][free] for r in kept]
    rest = linear.general_solve(sub, right)
    shape = list(rest)
    shape.insert(free, 1.0)
    first = next(x for x in shape if abs(x) > 1e-12)
    return [x / first for x in shape]


def _det(a):
    n = len(a)
    if n == 1:
        return a[0][0]
    if n == 2:
        return a[0][0] * a[1][1] - a[0][1] * a[1][0]
    total = None
    for j in range(n):
        minor = [row[:j] + row[j + 1 :] for row in a[1:]]
        term = a[0][j] * _det(minor)
        if j % 2:
            term = -term
        total = term if total is None else total + term
    return total


def _sqrt_range(value):
    """sqrt of lambda's range: omega, or a growth rate, per second."""
    return root(value)


def _unit(proven):
    return Quantity(1.0) if proven else 1.0


def _per(x):
    return x.dimension if isinstance(x, Quantity) else None


def _bare(value):
    """A quantity's value and radius, its dimension dropped: Krawczyk's test works in SI's
    numbers, dimensionless (A10.8)."""
    return Quantity(value.value, DIMENSIONLESS, value.radius)


def _dressed(x, dims):
    return [Quantity(v.value, d, v.radius) for v, d in zip(x, dims)]
