"""Tier 13a.2: the pressure projection of a velocity field on a periodic square grid.

A velocity is a VelocityField: two grids of floats, u[i][j] and v[i][j], at the place (i h, j h),
in the field's dimension. The field carries itself by the upwind step of 13a.1, component by
component, and that step does not keep it divergence-free. The projection solves laplacian p = div u*
and subtracts grad p (A13a.2.1, density one; p is the pressure over density).

The storage is float, as the Yee grid's is in 11c (YeeGrid, A11.39), and the inner loops of the
operators run on floats: a Quantity with its rounding radius per place and per operation would
multiply the cost of every sweep. at(i, j) reads a place as a Vector of Quantities, for readings
and tests, with one binary64 rounding as the radius.

The three operators use the same central differences, so laplacian is div(grad p) exactly: after
the projection the discrete divergence is the solver's residual and nothing else. The solver is
Gauss-Seidel on the 5-point stencil of stride two that laplacian is, stopped when the residual's
largest magnitude is at or below the tolerance (1e-12 per second); it refuses to return otherwise.

Derivation: the projection method is Chorin (1968), Mathematics of Computation 22, 745-762.
"""

TIER = (13, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import enforce
from mathematics.core.quantity import DIMENSIONLESS, UNIT_ROUNDOFF, Quantity
from mathematics.geometry.vector import Vector2
from physics.continuum.advection import CFL_TOLERANCE, courant_number

PROJECTION_TOLERANCE = 1e-12  # 1/s: the largest divergence the solver may leave (A13a.2.1)
MAX_SWEEPS = 20000  # A13a.2.1: sweeps before the solver refuses to converge


class VelocityField:
    """A velocity (u, v) on a periodic square grid: two float grids of one dimension (A13a.2.1).

    u, v: the components, u[i][j] and v[i][j], in the field's dimension, as floats
    dimension: the components' dimension, DIMENSIONLESS for a vortex in its own units
    """

    def __init__(self, u, v, dimension=DIMENSIONLESS):
        n = len(u)
        if n < 3 or len(v) != n or any(len(row) != n for row in list(u) + list(v)):
            raise ValueError(f"a periodic square grid of three or more places per side, not {n} (A13a.2.1)")
        self.u, self.v, self.dimension = u, v, dimension

    def at(self, i, j):
        """The velocity at place (i, j) as a Vector of Quantities, radius one binary64 rounding (A13a.2.1)."""
        components = (self.u[i][j], self.v[i][j])
        return Vector2(*(Quantity(c, self.dimension, UNIT_ROUNDOFF * abs(c)) for c in components))


def taylor_green(n, h):
    """The Taylor-Green vortex u = sin x cos y, v = -cos x sin y on n places of spacing h (A13a.2.1)."""
    xs = [i * h for i in range(n)]
    u = [[math.sin(x) * math.cos(y) for y in xs] for x in xs]
    v = [[-math.cos(x) * math.sin(y) for y in xs] for x in xs]
    return VelocityField(u, v, DIMENSIONLESS)


def divergence(field, h):
    """The central divergence (u_{i+1,j} - u_{i-1,j} + v_{i,j+1} - v_{i,j-1}) / 2h, periodic (A13a.2.1)."""
    u, v = field.u, field.v
    n = len(u)
    return [
        [(u[(i + 1) % n][j] - u[(i - 1) % n][j] + v[i][(j + 1) % n] - v[i][(j - 1) % n]) / (2.0 * h)
         for j in range(n)]
        for i in range(n)
    ]


def gradient(p, h, dimension=DIMENSIONLESS):
    """The central gradient of the grid p as a VelocityField of the given dimension (A13a.2.1)."""
    n = len(p)
    gx = [[(p[(i + 1) % n][j] - p[(i - 1) % n][j]) / (2.0 * h) for j in range(n)] for i in range(n)]
    gy = [[(p[i][(j + 1) % n] - p[i][(j - 1) % n]) / (2.0 * h) for j in range(n)] for i in range(n)]
    return VelocityField(gx, gy, dimension)


def laplacian(p, h):
    """div(grad p) with the central differences of divergence and gradient: the stride-two
    stencil (p_{i+2,j} + p_{i-2,j} + p_{i,j+2} + p_{i,j-2} - 4 p_{ij}) / 4h^2 (A13a.2.1)."""
    return divergence(gradient(p, h), h)


def _check_courant(speed, dt, h):
    """Refuses a step whose Courant number passes one for the speed (A13a.1.1)."""
    courant = courant_number(speed, dt, h)
    if courant > 1.0 + CFL_TOLERANCE:  # A13a.1.1: the Courant number at most one
        raise ValueError(f"the upwind step is stable only for |u| dt / h <= 1, not {courant}")


def _transport(phi, u, v, h, dt):
    """One upwind step of the scalar grid phi carried by the velocity (u, v) (A13a.1.1, A13a.2.1)."""
    n = len(phi)
    out = []
    for i in range(n):
        row = []
        for j in range(n):
            a = u[i][j]
            dphi_x = (phi[i][j] - phi[(i - 1) % n][j]) / h if a >= 0.0 else (phi[(i + 1) % n][j] - phi[i][j]) / h
            b = v[i][j]
            dphi_y = (phi[i][j] - phi[i][(j - 1) % n]) / h if b >= 0.0 else (phi[i][(j + 1) % n] - phi[i][j]) / h
            row.append(phi[i][j] - dt * (a * dphi_x + b * dphi_y))
        out.append(row)
    return out


def advect_self(field, h, dt):
    """The velocity carried one upwind step by itself, each component by the velocity (A13a.1.1, A13a.2.1)."""
    u, v = field.u, field.v
    _check_courant(max(abs(x) for row in u for x in row), dt, h)  # A13a.1.1: the u speed
    _check_courant(max(abs(x) for row in v for x in row), dt, h)  # A13a.1.1: the v speed
    return VelocityField(_transport(u, u, v, h, dt), _transport(v, u, v, h, dt), field.dimension)


def _worst_residual(p, b, h):
    """The largest magnitude of b - laplacian(p), over the grid (A13a.2.1)."""
    n = len(p)
    scale = 4.0 * h * h
    worst = 0.0
    for i in range(n):
        for j in range(n):
            stencil = p[(i + 2) % n][j] + p[(i - 2) % n][j] + p[i][(j + 2) % n] + p[i][(j - 2) % n]
            worst = max(worst, abs(b[i][j] - (stencil - 4.0 * p[i][j]) / scale))
    return worst


def solve_poisson(b, h, tolerance=PROJECTION_TOLERANCE):
    """Solves laplacian p = b by Gauss-Seidel to the residual tolerance; returns (p, sweeps) (A13a.2.1).

    Sweep: p_ij = (p_{i+2,j} + p_{i-2,j} + p_{i,j+2} + p_{i,j-2} - 4 h^2 b_ij) / 4.
    Null space: the four parity-class constants, which leave grad p unchanged; b is compatible.
    Rate: rho_J^2 per sweep, rho_J = (1 + cos(4 pi / n)) / 2, 0.925 at n = 32.
    Error: the divergence left is the residual, at most tol; the pressure is within n tol / lambda_1
    of the solution in the 2-norm, lambda_1 = sin^2(2 pi / n) / h^2, modulo the null space.
    """
    n = len(b)
    if n < 3:  # A13a.2.1: a periodic grid of three or more places per side
        raise ValueError(f"a periodic grid of three or more places per side, not {n}")
    p = [[0.0] * n for _ in range(n)]
    scale = 4.0 * h * h
    for sweep in range(1, MAX_SWEEPS + 1):
        for i in range(n):
            for j in range(n):
                stencil = p[(i + 2) % n][j] + p[(i - 2) % n][j] + p[i][(j + 2) % n] + p[i][(j - 2) % n]
                p[i][j] = (stencil - scale * b[i][j]) / 4.0
        if _worst_residual(p, b, h) <= tolerance:  # A13a.2.1: the residual at or below the tolerance
            return p, sweep
    raise ValueError(f"the projection did not reach the residual tolerance in {MAX_SWEEPS} sweeps (A13a.2.1)")


def project(field, h, tolerance=PROJECTION_TOLERANCE, projected=True):
    """The velocity minus grad p, where laplacian p = div field: its divergence is the residual (A13a.2.1).
    `projected` is the universe's A13a.2.1: True in ours. Where the universe bends the incompressibility, no pressure
    acts and the field is returned as it came, its divergence what the self-advection left."""
    enforce("A13a.2.1", isinstance(projected, bool), f"the projection is on or off, not {projected!r}", TypeError)
    if not projected:  # A13a.2.1, as the universe has it: no pressure, nothing removes the divergence
        return field
    p, _ = solve_poisson(divergence(field, h), h, tolerance)
    g = gradient(p, h, field.dimension)
    n = len(field.u)
    u_new = [[field.u[i][j] - g.u[i][j] for j in range(n)] for i in range(n)]
    v_new = [[field.v[i][j] - g.v[i][j] for j in range(n)] for i in range(n)]
    return VelocityField(u_new, v_new, field.dimension)


def max_divergence(field, h):
    """The largest magnitude of the central divergence of field, in 1/s (A13a.2.1)."""
    return max(abs(x) for row in divergence(field, h) for x in row)
