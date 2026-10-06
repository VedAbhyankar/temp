"""Proofs that an equation has exactly one solution in a box: Krawczyk's test, and the
implicit midpoint step proven by it.

For F(x) = 0, take a box X = c +- r about an approximate solution c, Y a float inverse of
F'(c), and
    K(X) = c - Y F(c) + (I - Y F'(X)) (X - c),
with F'(X) evaluated on the box itself, which the engine's arithmetic encloses. If K(X)
lies inside X, F has exactly one zero in X, and it lies in K(X) (R. Krawczyk, Computing
4, 187 (1969); Moore, Kearfott and Cloud, Introduction to Interval Analysis (2009), ch. 8).
The implicit midpoint step is such an equation, F(z1) = z1 - z0 - h X((z0 + z1) / 2), and
its Jacobian at the solution is the Cayley transform (I - h/2 A)^-1 (I + h/2 A), A the
phase velocity's Jacobian there: symplectic for any H (A10.7, A10.8).

Derivation: docs/tier_notes/tier10.md, "The implicit step, proven".
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, require
from engine.tier10_analytical import integrators, linear
from engine.tier10_analytical.coordinates import PhaseState

GROWTH = 1e-11  # the box's half-width about the float solution, as a share of each size


def krawczyk(residual, jacobian, centre, radius):
    """K(X) if it lies inside X = centre +- radius, proving one zero of F there; else None.

    residual(x): F at a point, dimensionless quantities; jacobian(x): F' at a point or on
    a box (quantities with radii), dimensionless (A10.8)."""
    n = len(centre)
    point = [Quantity(c) for c in centre]
    box = [Quantity(c, DIMENSIONLESS, r) for c, r in zip(centre, radius)]
    f = residual(point)
    y = linear.inverse([[e.value for e in row] for row in jacobian(point)])
    over_box = jacobian(box)
    found = []
    for i in range(n):
        k = point[i]
        for j in range(n):
            k = k - y[i][j] * f[j]
        for j in range(n):
            share = Quantity(1.0 if i == j else 0.0)
            for m in range(n):
                share = share - y[i][m] * over_box[m][j]
            k = k + share * Quantity(0.0, DIMENSIONLESS, radius[j])
        if not (centre[i] - radius[i] < k.lower and k.upper < centre[i] + radius[i]):
            return None  # A10.8: K(X) leaves X, so nothing is proven
        found.append(k)
    return found


def prove_midpoint_step(system, start, end, dt):
    """The implicit midpoint step from `start` (floats) proven to have exactly one solution
    near `end` (floats), by Krawczyk's test: a PhaseState of quantities holding it, or
    None where the test fails (A10.8)."""
    units = _units(system)
    z0 = [Quantity(x, u.dimension) for x, u in zip(start.flat(), units)]
    t_middle = Quantity(start.t, SECOND) + 0.5 * Quantity(dt, SECOND)
    h = Quantity(dt, SECOND)
    centre = list(end.flat())
    radius = [GROWTH * max(abs(c), 1e-3) for c in centre]

    def residual(x):
        z = [xi * u for xi, u in zip(x, units)]
        middle = [0.5 * (a + b) for a, b in zip(z0, z)]
        rates = integrators.phase_field(system, middle, t_middle)
        return [(zi - ai - h * r) / u for zi, ai, r, u in zip(z, z0, rates, units)]

    def jacobian(x):
        z = [xi * u for xi, u in zip(x, units)]
        middle = [0.5 * (a + b) for a, b in zip(z0, z)]
        slopes = integrators.field_jacobian(system, middle, t_middle)
        n = len(z)
        return [[_plain((1.0 if i == j else 0.0) - 0.5 * h * slopes[i][j] * units[j] / units[i])
                 for j in range(n)] for i in range(n)]  # fmt: skip

    proven = krawczyk(residual, jacobian, centre, radius)
    if proven is None:
        return None
    z = [k * u for k, u in zip(proven, units)]
    n = len(z) // 2
    return PhaseState(z[:n], z[n:], Quantity(start.t, SECOND) + h)


def midpoint_jacobian(system, start, proven_end, dt):
    """Phi of the implicit midpoint step: (I - h/2 A)^-1 (I + h/2 A), A the phase
    velocity's Jacobian at the midpoint of the proven step, in the proven arithmetic."""
    units = _units(system)
    z0 = [Quantity(x, u.dimension) for x, u in zip(start.flat(), units)]
    middle = [0.5 * (a + b) for a, b in zip(z0, proven_end.flat())]
    h = Quantity(dt, SECOND)
    slopes = integrators.field_jacobian(system, middle, Quantity(start.t, SECOND) + 0.5 * h)
    n = len(z0)
    plain = [[_plain(h * slopes[i][j] * units[j] / units[i]) for j in range(n)] for i in range(n)]
    minus = [[Quantity(1.0 if i == j else 0.0) - 0.5 * plain[i][j] for j in range(n)]
             for i in range(n)]  # fmt: skip
    plus = [[Quantity(1.0 if i == j else 0.0) + 0.5 * plain[i][j] for j in range(n)]
            for i in range(n)]  # fmt: skip
    phi = linear.multiply(linear.inverse(minus), plus)
    return [[phi[i][j] * units[i] / units[j] for j in range(n)] for i in range(n)]


def _units(system):
    """One unit quantity per phase coordinate: each q's dimension, then each p's."""
    dims = system.coordinates.dimensions + system.coordinates.momentum_dimensions()
    return [Quantity(1.0, d) for d in dims]


def _plain(value):
    """A dimensionless quantity, or a float made one."""
    if isinstance(value, Quantity):
        return require(value, DIMENSIONLESS, "a scaled entry")
    return Quantity(float(value))
