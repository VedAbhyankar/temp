"""Tier 13a.2.2: the lid-driven cavity, a square of incompressible fluid in a box whose top wall moves.

The walls are y = 0 and y = L (the lid, at speed U along x) and x = 0 and x = L (fixed). The walled
grid is staggered (MAC, Harlow and Welch 1965): u sits on the vertical faces, x = i h, and v on the
horizontal faces, y = j h; the pressure sits at the cell centres. Each wall's normal velocity is
zero on its face, so the walls pass no fluid and the faces the walls cut are never corrected.

The step is Chorin's projection (1968). The predictor advances u* with the upwind advection and the
explicit viscous diffusion, the tangential no-slip at a wall taken by ghost cells (A13a.2.2). The
pressure is solved by SOR on the cell-centred five-point Laplacian with the Neumann condition at each
wall (A13a.2.2): the ghost cell mirrors the neighbour. Its right side is div u* / dt, the discrete
divergence of the face velocities, so the Poisson operator and the divergence are the same stencil
and no checkerboard mode is admitted. The corrector subtracts the gradient of phi = dt p.

The reference is Ghia, Ghia and Shin (1982), Table I, the centreline x = 1/2 at Re = 100.
"""

TIER = (13, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import PRECONDITION, enforce

PRESSURE_TOLERANCE = 1e-6  # 1/s: the largest divergence left after the correction (A13a.2.2)
STEADY_TOLERANCE = 1e-3  # 1/s: the largest rate of change of a face velocity at steady state (A13a.2.2)
MAX_SWEEPS = 5000  # A13a.2.2: SOR sweeps before the solver refuses to converge
SOR_OMEGA = 1.8  # over-relaxation of the Poisson sweep, between 1 and 2 (A13a.2.2)
MAX_TIME = 60.0  # s: the time limit of a run, in the cavity's units (L = U = 1)


class CavityState:
    """The cavity after a run: u[i][j] on the vertical faces (N+1 by N), v[i][j] on the horizontal faces
    (N by N+1), phi[i][j] = dt p at the cell centres (N by N), with the time and the steady flag (A13a.2.2)."""

    def __init__(self, n, h, nu, lid, u, v, phi, time, steps, steady):
        self.n, self.h, self.nu, self.lid = n, h, nu, lid
        self.u, self.v, self.phi = u, v, phi
        self.time, self.steps, self.steady = time, steps, steady


def _ghost_u(u, i, j, n, lid):
    """u at the face column i and the row j in -1..n: the ghost rows mirror each wall (A13a.2.2)."""
    if j < 0:  # A13a.2.2: no slip at y = 0, the ghost is the negative of its neighbour
        return -u[i][0]
    if j >= n:  # A13a.2.2: no slip at the lid, the ghost makes the mean of its neighbour and 2 U
        return 2.0 * lid - u[i][n - 1]
    return u[i][j]


def _ghost_v(v, i, j, n):
    """v at the face row j and the column i in -1..n: the ghost columns mirror the side walls (A13a.2.2)."""
    if i < 0:  # A13a.2.2: no slip at x = 0
        return -v[0][j]
    if i >= n:  # A13a.2.2: no slip at x = L
        return -v[n - 1][j]
    return v[i][j]


def _predict(u, v, n, h, nu, lid, dt):
    """u* and v*: the upwind advection and the explicit diffusion for one step, on the interior faces (A13a.2.2)."""
    us = [[0.0] * n for _ in range(n + 1)]
    vs = [[0.0] * (n + 1) for _ in range(n)]
    h2 = h * h
    for i in range(1, n):
        for j in range(n):
            c = u[i][j]
            va = 0.25 * (v[i - 1][j] + v[i - 1][j + 1] + v[i][j] + v[i][j + 1])  # v at the face's place
            dudx = (c - u[i - 1][j]) / h if c >= 0.0 else (u[i + 1][j] - c) / h  # A13a.2.2: upwind in x
            dudy = (c - _ghost_u(u, i, j - 1, n, lid)) / h if va >= 0.0 else (_ghost_u(u, i, j + 1, n, lid) - c) / h
            lap = (u[i + 1][j] + u[i - 1][j] - 2.0 * c) / h2 + (
                _ghost_u(u, i, j + 1, n, lid) + _ghost_u(u, i, j - 1, n, lid) - 2.0 * c) / h2
            us[i][j] = c + dt * (nu * lap - (c * dudx + va * dudy))  # A13a.2.2: the predictor
    for i in range(n):
        for j in range(1, n):
            c = v[i][j]
            ua = 0.25 * (u[i][j - 1] + u[i + 1][j - 1] + u[i][j] + u[i + 1][j])  # u at the face's place
            dvdx = (c - _ghost_v(v, i - 1, j, n)) / h if ua >= 0.0 else (_ghost_v(v, i + 1, j, n) - c) / h
            dvdy = (c - v[i][j - 1]) / h if c >= 0.0 else (v[i][j + 1] - c) / h  # A13a.2.2: upwind in y
            lap = (_ghost_v(v, i + 1, j, n) + _ghost_v(v, i - 1, j, n) - 2.0 * c) / h2 + (
                v[i][j + 1] + v[i][j - 1] - 2.0 * c) / h2
            vs[i][j] = c + dt * (nu * lap - (ua * dvdx + c * dvdy))  # A13a.2.2: the predictor
    return us, vs


def _cell_divergence(us, vs, n, h):
    """The divergence at the cell centres from the face velocities, the right side of the Poisson solve (A13a.2.2)."""
    return [[(us[i + 1][j] - us[i][j] + vs[i][j + 1] - vs[i][j]) / h for j in range(n)] for i in range(n)]


def _poisson_residual(phi, b, n, h):
    """The largest magnitude of b - laplacian phi with the Neumann ghosts, over the cells (A13a.2.2)."""
    h2 = h * h
    worst = 0.0
    for i in range(n):
        for j in range(n):
            s, k = _neighbour_sum(phi, i, j, n)
            worst = max(worst, abs(b[i][j] - (s - k * phi[i][j]) / h2))
    return worst


def _neighbour_sum(phi, i, j, n):
    """The sum of the in-domain neighbours of cell (i, j) and their number k; a missing neighbour is the
    ghost cell, which mirrors (i, j) itself, so the Neumann condition holds on the wall (A13a.2.2)."""
    s, k = 0.0, 0
    if i > 0:
        s += phi[i - 1][j]
        k += 1
    if i < n - 1:
        s += phi[i + 1][j]
        k += 1
    if j > 0:
        s += phi[i][j - 1]
        k += 1
    if j < n - 1:
        s += phi[i][j + 1]
        k += 1
    return s, k


def _poisson(b, phi, n, h):
    """Solves laplacian phi = b by SOR with the Neumann ghosts, warm-started from phi, to PRESSURE_TOLERANCE.
    The sweep is phi_ij = (sum of in-domain neighbours - h^2 b_ij) / k (A13a.2.2). The right side has zero
    sum over the cells, since the walls pass no fluid, so the system is consistent; it refuses to return
    unless the residual reaches the tolerance within MAX_SWEEPS sweeps (A13a.2.2)."""
    h2 = h * h
    for sweep in range(1, MAX_SWEEPS + 1):
        for i in range(n):
            for j in range(n):
                s, k = _neighbour_sum(phi, i, j, n)
                gs = (s - h2 * b[i][j]) / k
                phi[i][j] += SOR_OMEGA * (gs - phi[i][j])
        if sweep % 4 == 0 and _poisson_residual(phi, b, n, h) <= PRESSURE_TOLERANCE:  # A13a.2.2: the residual check
            return sweep
    raise ValueError(f"the cavity's pressure did not reach the tolerance in {MAX_SWEEPS} sweeps (A13a.2.2)")


def _correct(us, vs, phi, n, h):
    """The velocity minus the gradient of phi on the interior faces; the walls' faces stay zero (A13a.2.2)."""
    u = [[0.0] * n for _ in range(n + 1)]
    v = [[0.0] * (n + 1) for _ in range(n)]
    for i in range(1, n):
        for j in range(n):
            u[i][j] = us[i][j] - (phi[i][j] - phi[i - 1][j]) / h
    for i in range(n):
        for j in range(1, n):
            v[i][j] = vs[i][j] - (phi[i][j] - phi[i][j - 1]) / h
    return u, v


POSITIVE = "positive"  # our universe's viscosity: nu above zero, so Re above zero (A13a.2.2)
SIGNS = (POSITIVE, "either")  # the rules a universe may bend A13a.2.2's sign to: "either" admits nu below zero too


def checked_signs(signs):
    """The signs a viscosity may take: "positive" in our universe, else "either" (A13a.2.2)."""
    enforce("A13a.2.2", signs in SIGNS,  # a setting outside the list names no rule
            f"the signs a viscosity may take are one of {SIGNS}, not {signs!r}", ValueError)  # fmt: skip
    return signs


def checked_reynolds(reynolds, signs=POSITIVE):
    """Re as the universe has A13a.2.2: above zero in ours; nonzero, of either sign, where it is bent. Re below zero is
    nu below zero: the viscous term nu laplacian u then adds to the velocity's curvature in place of smoothing it."""
    checked_signs(signs)
    holds = reynolds > 0.0 if signs == POSITIVE else reynolds != 0.0  # A13a.2.2, as the universe has it
    enforce("A13a.2.2", holds, f"a Reynolds number {'above zero' if signs == POSITIVE else 'not zero'}, not {reynolds}",
            ValueError, lift=PRECONDITION)  # fmt: skip
    return reynolds


def stable_time_step(n, lid, nu, length=1.0):
    """A step below the explicit bound 1 / (2 U / h + 4 |nu| / h^2), with a factor 0.9 (A13a.2.2)."""
    h = length / n
    return 0.9 / (2.0 * lid / h + 4.0 * abs(nu) / (h * h))


def start(n, reynolds, lid=1.0, length=1.0, signs=POSITIVE):
    """The cavity at rest at time zero, of n places per side, Re = U L / nu (A13a.2.2). `signs` is the universe's
    A13a.2.2: Re may be below zero where it is bent."""
    checked_reynolds(reynolds, signs)  # A13a.2.2, as the universe has it
    if n < 4:  # A13a.2.2: the cavity has four or more places per side
        raise ValueError(f"a cavity of four or more places per side, not {n}")
    h = length / n
    nu = lid * length / reynolds  # m^2/s: the kinematic viscosity from Re = U L / nu
    u = [[0.0] * n for _ in range(n + 1)]
    v = [[0.0] * (n + 1) for _ in range(n)]
    phi = [[0.0] * n for _ in range(n)]
    return CavityState(n, h, nu, lid, u, v, phi, 0.0, 0, False)


def step(state, dt):
    """One projection step of length dt from the state, refused past the explicit bound read at the fastest face
    (A13a.2.2): the predictor, the Poisson solve from the state's
    phi (warm start, copied, so the old state is left as it was), and the corrector (A13a.2.2).
    Returns the new state; its steady flag is False, the steady criterion being the caller's (rate)."""
    n, h = state.n, state.h
    fastest = max(state.lid, max(abs(x) for row in state.u for x in row), max(abs(x) for row in state.v for x in row))
    bound = 1.0 / (2.0 * fastest / h + 4.0 * abs(state.nu) / (h * h))  # m/s, s: the explicit bound at the fastest face
    enforce("A13a.2.2", dt <= bound,  # the bound of the call holds while no face outruns the lid
            f"the cavity's step is stable only up to 1 / (2 |u|max / h + 4 |nu| / h^2) = {bound:.6g} s with the fastest "
            f"face at {fastest:.6g} m/s, not {dt:.6g} s", ValueError)  # fmt: skip
    us, vs = _predict(state.u, state.v, n, h, state.nu, state.lid, dt)
    b = _cell_divergence(us, vs, n, h)
    phi = [row[:] for row in state.phi]
    _poisson(b, phi, n, h)
    u, v = _correct(us, vs, phi, n, h)
    return CavityState(n, h, state.nu, state.lid, u, v, phi, state.time + dt, state.steps + 1, False)


def rate(old, new, dt):
    """The largest rate of change of a face velocity from old to new over dt, in m/s^2 (A13a.2.2)."""
    n = new.n
    return max(
        max(abs(new.u[i][j] - old.u[i][j]) for i in range(n + 1) for j in range(n)),
        max(abs(new.v[i][j] - old.v[i][j]) for i in range(n) for j in range(n + 1)),
    ) / dt


def run_to_steady(n, reynolds, lid=1.0, length=1.0, tolerance=STEADY_TOLERANCE, max_time=MAX_TIME):
    """The cavity from rest, stepped until the largest rate of change of a face velocity is at or below the
    tolerance (the steady criterion, A13a.2.2), or until max_time. Re = U L / nu (A13a.2.2)."""
    state = start(n, reynolds, lid, length)
    dt = stable_time_step(n, lid, state.nu, length)
    while state.time < max_time:
        new = step(state, dt)
        steady = rate(state, new, dt) <= tolerance  # A13a.2.2: the steady criterion
        state = new
        if steady:
            state.steady = True
            break
    return state


def max_divergence(state):
    """The largest magnitude of the discrete divergence of the state's faces, in 1/s (A13a.2.2)."""
    n, h = state.n, state.h
    return max(
        abs(state.u[i + 1][j] - state.u[i][j] + state.v[i][j + 1] - state.v[i][j]) / h
        for i in range(n) for j in range(n)
    )


def centreline_profile(state):
    """The u along the vertical centreline x = 1/2 as (y, u) pairs at the cell centres (A13a.2.2)."""
    n = state.n
    if n % 2:  # A13a.2.2: x = 1/2 is a face only for an even number of places
        raise ValueError(f"the centreline x = 1/2 is a face only for an even number of places, not {n}")
    column = state.u[n // 2]
    return [((j + 0.5) * state.h, column[j]) for j in range(n)]


def centreline_minimum(state):
    """The minimum of u along the centreline, by a parabola through the three cells about the least one,
    as (u_min, y_min) (A13a.2.2). The parabola's vertex is the labelled estimate of the minimum's place."""
    profile = centreline_profile(state)
    values = [u for _, u in profile]
    j = min(range(len(values)), key=lambda k: values[k])
    if j == 0 or j == len(values) - 1:  # A13a.2.2: the minimum is interior to the centreline
        return values[j], profile[j][0]
    a, b, c = values[j - 1], values[j], values[j + 1]
    denom = a + c - 2.0 * b
    offset = 0.5 * (a - c) / denom if denom != 0.0 else 0.0
    u_min = b - 0.25 * (a - c) * offset
    return u_min, profile[j][0] + offset * state.h


def centreline_value(state, y):
    """u on the centreline x = 1/2 at the height y, by the parabola through the three cell centres nearest y
    (A13a.2.2). A tabulated reference gives u at its own grid's places; this reads the run at the same place."""
    profile = centreline_profile(state)
    n = len(profile)
    if not profile[0][0] <= y <= profile[-1][0]:  # A13a.2.2: y between the first and the last cell centre
        raise ValueError(f"y = {y} lies outside the cell centres {profile[0][0]} to {profile[-1][0]}")
    j = min(max(int(round(y / state.h - 0.5)), 1), n - 2)
    (y0, a), (y1, b), (y2, c) = profile[j - 1], profile[j], profile[j + 1]
    return (a * (y - y1) * (y - y2) / ((y0 - y1) * (y0 - y2)) + b * (y - y0) * (y - y2) / ((y1 - y0) * (y1 - y2))
            + c * (y - y0) * (y - y1) / ((y2 - y0) * (y2 - y1)))


def richardson(sides, values):
    """The observed order p and the h -> 0 limit from three grids of n places per side (A13a.2.2).

    f(h) = f0 + C h^p through the three (1/n, f) points, p by bisection on the ratio of the differences,
    which is monotone in p; the grids need not be refined by a constant ratio. Returns (p, f0)."""
    (h1, h2, h3), (f1, f2, f3) = [1.0 / n for n in sides], values
    if not h1 > h2 > h3 or (f1 - f2) * (f2 - f3) <= 0.0:  # A13a.2.2: three refined grids, monotone in h
        raise ValueError("Richardson's estimate needs three refined grids whose values move one way")
    ratio = (f1 - f2) / (f2 - f3)
    gap = lambda p: (h1 ** p - h2 ** p) / (h2 ** p - h3 ** p) - ratio
    lo, hi = 0.01, 8.0
    if gap(lo) * gap(hi) > 0.0:  # A13a.2.2: an order between 0.01 and 8
        raise ValueError(f"no order between {lo} and {hi} fits the ratio {ratio}")
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if gap(lo) * gap(mid) <= 0.0 else (mid, hi)
    p = 0.5 * (lo + hi)
    return p, f3 - (f2 - f3) * h3 ** p / (h2 ** p - h3 ** p)
