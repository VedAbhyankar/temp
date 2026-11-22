"""Tier 13a.3: Poiseuille flow in a channel with an inflow at x = 0 and an outflow at x = L (A13a.3.1 to A13a.3.4).

The channel is the walled grid of 13a.2.2 with its two ends opened. The walls y = 0 and y = H are the cavity's
(no slip by ghost rows, A13a.2.2; the normal velocity zero on them). The fluid is driven by a uniform body force
G per unit mass, the pressure drop G L per unit density (A13a.3.2). The step is Chorin's projection (1968): the
predictor advances u* by the upwind advection, the explicit diffusion and G; the pressure solve gives phi = dt p
(so that lap phi = div u*, as in cavity.py), and the corrector subtracts grad phi.

The ends. At the inflow x = 0 the normal velocity u is the prescribed steady profile of the one-dimensional scheme
(A13a.3.3) and is not corrected. At the outflow x = L the predicted u* is the last interior column (zero gradient),
the pressure is fixed at zero on the outflow face (a Dirichlet condition, ghost phi = -phi_cell), and the outflow
velocity is corrected by the gradient over half a place from the last cell's centre to the face (A13a.5.1), so the
flux leaves the channel wherever the pressure sends it. The
tangential velocities at both ends take the zero-gradient ghost.

The steady state of this scheme is x-independent: the pressure is zero, and the discrete parabola of the
one-dimensional problem is the whole solution, as the test in tests/test_tier13a_channel.py states.
"""

TIER = (13, "a")  # the tier that introduced this module

import math

PRESSURE_TOLERANCE = (
    1e-6  # 1/s: the largest residual of lap phi = div u* left after the solve (A13a.3.1)
)
STEADY_TOLERANCE = (
    1e-5  # m/s^2: the largest rate of change of a face velocity at steady state (A13a.3.1)
)
MAX_SWEEPS = 5000  # A13a.3.1: SOR sweeps before the solver refuses to converge
SOR_OMEGA = 1.7  # over-relaxation of the Poisson sweep, between 1 and 2 (A13a.3.1)
SAFETY = 0.5  # the step's fraction of the explicit bounds (A13a.3.4)
MAX_TIME_VISCOUS = 40.0  # run limit in viscous times H^2 / nu (A13a.3.1)


class ChannelState:
    """The channel after a run: u[i][j] on the faces x = i h (i = 0..nx, nx + 1 columns) at y = (j + 1/2) h
    (ny rows); v[i][j] on the faces y = j h (j = 0..ny, ny + 1 rows) at x = (i + 1/2) h; phi[i][j] = dt p at the
    cell centres (nx by ny); with the time, the step count and the steady flag (A13a.3.1)."""

    def __init__(self, nx, ny, h, nu, g, height, u, v, phi, time, steps, steady):
        self.nx, self.ny, self.h, self.nu, self.g, self.height = nx, ny, h, nu, g, height
        self.u, self.v, self.phi = u, v, phi
        self.time, self.steps, self.steady = time, steps, steady


def continuum_parabola(y, g, nu, height):
    """The continuum Poiseuille profile G y (H - y) / (2 nu) at height y, in m/s (A13a.3.3)."""
    return g * y * (height - y) / (2.0 * nu)


def centre_speed(g, nu, height):
    """The continuum centre speed G H^2 / (8 nu), in m/s, the profile's largest value (A13a.3.3)."""
    return g * height * height / (8.0 * nu)


def cell_centres(ny, h):
    """The (y, index) of each row's centre (j + 1/2) h, j = 0..ny-1 (A13a.3.1)."""
    return [((j + 0.5) * h, j) for j in range(ny)]


def _thomas(sub, diag, sup, rhs):
    """Solves a tridiagonal system by Thomas's algorithm; the sub-diagonal has n - 1 entries (A13a.3.3)."""
    n = len(diag)
    c, d = [0.0] * n, [0.0] * n
    c[0] = sup[0] / diag[0] if n > 1 else 0.0
    d[0] = rhs[0] / diag[0]
    for k in range(1, n):
        denom = diag[k] - sub[k - 1] * c[k - 1]
        if denom == 0.0:  # A13a.3.3: the pivots of the steady system are nonzero, refused otherwise
            raise ValueError("a zero pivot in the steady profile's tridiagonal system (A13a.3.3)")
        c[k] = sup[k] / denom if k < n - 1 else 0.0
        d[k] = (rhs[k] - sub[k - 1] * d[k - 1]) / denom
    x = [0.0] * n
    x[-1] = d[-1]
    for k in range(n - 2, -1, -1):
        x[k] = d[k] - c[k] * x[k + 1]
    return x


def steady_profile(ny, h, nu, g):
    """The steady u at the ny row centres of the one-dimensional scheme (A13a.3.3): nu (u_{j+1} - 2 u_j + u_{j-1})
    / h^2 + G = 0 in the interior, with the wall ghosts u_{-1} = -u_0 and u_ny = -u_{ny-1} (13a.2.2's no slip).
    Its ends read nu (u_1 - 3 u_0) / h^2 + G = 0. Solved exactly by Thomas's algorithm, in m/s."""
    if ny < 2:  # A13a.3.1: at least two rows across the channel
        raise ValueError(f"a channel of two or more rows, not {ny}")
    rhs = [-g * h * h / nu] * ny
    diag = [-2.0] * ny
    diag[0] = -3.0
    diag[-1] = -3.0
    off = [1.0] * (ny - 1)
    return _thomas(off, diag, off, rhs)


def start(nx, ny, nu, g, height=1.0):
    """The channel at rest at time zero, with its inflow set to the steady profile of A13a.3.3 (A13a.3.1, A13a.3.2)."""
    if nx < 2 or ny < 2:  # A13a.3.1: at least two places each way
        raise ValueError(f"a channel of two or more places each way, not {nx} by {ny}")
    if (
        nu <= 0.0 or g <= 0.0 or height <= 0.0
    ):  # A13a.3.2: a positive viscosity, body force and width
        raise ValueError("the channel needs a positive viscosity, body force and width (A13a.3.2)")
    h = height / ny
    inflow = steady_profile(ny, h, nu, g)
    u = [[0.0] * ny for _ in range(nx + 1)]
    for j in range(ny):
        u[0][j] = inflow[j]  # A13a.3.1: the inflow is prescribed and not corrected
    v = [[0.0] * (ny + 1) for _ in range(nx)]
    phi = [[0.0] * ny for _ in range(nx)]
    return ChannelState(nx, ny, h, nu, g, height, u, v, phi, 0.0, 0, False)


def stable_time_step(nx, ny, nu, g, height=1.0):
    """A step SAFETY times the explicit bounds, the diffusion one h^2 / (4 nu) and the advection one h / U_ref
    with U_ref the centre speed (A13a.3.4)."""
    h = height / ny
    u_ref = centre_speed(g, nu, height)
    return SAFETY * min(h * h / (4.0 * nu), h / u_ref)


def _ghost_u(u, i, j, ny):
    """u at the face column i and the row j in -1..ny: the walls mirror as the cavity's (A13a.2.2)."""
    if j < 0:  # A13a.2.2: no slip at y = 0
        return -u[i][0]
    if j >= ny:  # A13a.3.1: no slip at y = H, the top wall at rest
        return -u[i][ny - 1]
    return u[i][j]


def _ghost_v_x(v, i, j, nx):
    """v at the column i in -1..nx: the open ends take the zero-gradient ghost (A13a.3.1)."""
    i = min(max(i, 0), nx - 1)
    return v[i][j]


def _predict(u, v, nx, ny, h, nu, g, dt, inflow):
    """u* and v*: upwind advection, explicit diffusion and the body force G for one step, on the interior faces
    (A13a.3.1). The outflow column is the last interior column, the zero-gradient prediction (A13a.3.1).
    """
    us = [[0.0] * ny for _ in range(nx + 1)]
    vs = [[0.0] * (ny + 1) for _ in range(nx)]
    h2 = h * h
    for j in range(ny):
        us[0][j] = inflow[j]  # A13a.3.1: the inflow stays at its profile
        us[nx][j] = u[nx - 1][
            j
        ]  # A13a.3.1: zero gradient at the outflow, predicted from the last column
    for i in range(1, nx):
        for j in range(ny):
            c = u[i][j]
            va = 0.25 * (
                v[i - 1][j] + v[i - 1][j + 1] + v[i][j] + v[i][j + 1]
            )  # v at the face's place
            dudx = (c - u[i - 1][j]) / h if c >= 0.0 else (u[i + 1][j] - c) / h  # upwind in x
            ug_below = _ghost_u(u, i, j - 1, ny)
            ug_above = _ghost_u(u, i, j + 1, ny)
            dudy = (
                (c - ug_below) / h if va >= 0.0 else (ug_above - c) / h
            )  # upwind in y, the ghost at a wall
            lap = (u[i + 1][j] + u[i - 1][j] - 2.0 * c) / h2 + (ug_above + ug_below - 2.0 * c) / h2
            us[i][j] = c + dt * (
                nu * lap - (c * dudx + va * dudy) + g
            )  # A13a.3.2: the body force G
    for i in range(nx):
        for j in range(1, ny):
            c = v[i][j]
            ua = 0.25 * (
                u[i][j - 1] + u[i + 1][j - 1] + u[i][j] + u[i + 1][j]
            )  # u at the face's place
            dvdx = (
                (c - _ghost_v_x(v, i - 1, j, nx)) / h
                if ua >= 0.0
                else (_ghost_v_x(v, i + 1, j, nx) - c) / h
            )
            dvdy = (c - v[i][j - 1]) / h if c >= 0.0 else (v[i][j + 1] - c) / h  # upwind in y
            lap = (_ghost_v_x(v, i + 1, j, nx) + _ghost_v_x(v, i - 1, j, nx) - 2.0 * c) / h2 + (
                v[i][j + 1] + v[i][j - 1] - 2.0 * c
            ) / h2
            vs[i][j] = c + dt * (nu * lap - (ua * dvdx + c * dvdy))
    return us, vs


def _cell_divergence(us, vs, nx, ny, h):
    """The divergence at the cell centres from the face velocities, the right side of the pressure solve (A13a.3.1)."""
    return [
        [(us[i + 1][j] - us[i][j] + vs[i][j + 1] - vs[i][j]) / h for j in range(ny)]
        for i in range(nx)
    ]


def _neighbours(phi, i, j, nx, ny):
    """The sum s of the in-domain neighbours of cell (i, j), their number k, and d = 1 at the outflow, where the
    ghost is -phi_cell (phi zero on the face), 0 elsewhere (A13a.3.1). Walls and the inflow take the mirror,
    which drops out of the sum: the Neumann condition."""
    s, k = 0.0, 0
    if i > 0:
        s += phi[i - 1][j]
        k += 1
    if i < nx - 1:
        s += phi[i + 1][j]
        k += 1
    if j > 0:
        s += phi[i][j - 1]
        k += 1
    if j < ny - 1:
        s += phi[i][j + 1]
        k += 1
    d = 1 if i == nx - 1 else 0  # A13a.3.1: the outflow is Dirichlet, phi = 0 on the face
    return s, k, d


def _poisson_residual(phi, b, nx, ny, h):
    """The largest magnitude of b - lap phi over the cells, with the Neumann and Dirichlet ghosts (A13a.3.1).
    lap phi h^2 = s - (k + 2 d) phi_cell, the ghost of the outflow being -phi_cell."""
    h2 = h * h
    worst = 0.0
    for i in range(nx):
        for j in range(ny):
            s, k, d = _neighbours(phi, i, j, nx, ny)
            lap = (s - (k + 2 * d) * phi[i][j]) / h2
            worst = max(worst, abs(b[i][j] - lap))
    return worst


def _poisson(b, phi, nx, ny, h):
    """Solves lap phi = b by SOR, warm-started from phi, to PRESSURE_TOLERANCE, refusing to return unless the
    residual reaches it within MAX_SWEEPS sweeps (A13a.3.1). The sweep is phi = (s - h^2 b) / (k + 2 d).
    """
    h2 = h * h
    for sweep in range(1, MAX_SWEEPS + 1):
        for i in range(nx):
            for j in range(ny):
                s, k, d = _neighbours(phi, i, j, nx, ny)
                gs = (s - h2 * b[i][j]) / (k + 2 * d)
                phi[i][j] += SOR_OMEGA * (gs - phi[i][j])
        if sweep % 4 == 0 and _poisson_residual(phi, b, nx, ny, h) <= PRESSURE_TOLERANCE:
            return sweep
    raise ValueError(
        f"the channel's pressure did not reach the tolerance in {MAX_SWEEPS} sweeps (A13a.3.1)"
    )


def _correct(us, vs, phi, nx, ny, h, inflow):
    """The velocity minus the gradient of phi on the faces the solve governs; the walls' normal faces stay zero,
    the inflow stays at its profile, and the outflow face takes the gradient of phi over half a place, phi = 0 on
    the face and the cell centre half a place inside it (A13a.3.1, A13a.5.1).
    """
    u = [[0.0] * ny for _ in range(nx + 1)]
    v = [[0.0] * (ny + 1) for _ in range(nx)]
    for j in range(ny):
        u[0][j] = inflow[j]
    for i in range(1, nx):
        for j in range(ny):
            u[i][j] = us[i][j] - (phi[i][j] - phi[i - 1][j]) / h
    for j in range(ny):
        # A13a.3.1: phi = 0 on the outflow face, half a place from the last cell's centre (the Dirichlet ghost -phi
        # of the solve, whose face sits at h/2); the gradient over h/2 makes the corrected divergence vanish there.
        u[nx][j] = us[nx][j] - (0.0 - phi[nx - 1][j]) / (0.5 * h)
    for i in range(nx):
        for j in range(1, ny):
            v[i][j] = vs[i][j] - (phi[i][j] - phi[i][j - 1]) / h
    return u, v


def step(state, dt):
    """One projection step of length dt from the state, warm-started from its phi, the old state left as it was.
    Refuses a dt above the explicit diffusion bound h^2 / (4 nu) of A13a.3.4; the advection bound is the labelled
    estimate that stable_time_step keeps below; the step does not check it (A13a.3.4). Returns the new state; its steady flag is False (the criterion is the caller's, A13a.3.1).
    """
    nx, ny, h = state.nx, state.ny, state.h
    bound_diffusion = h * h / (4.0 * state.nu)
    if dt > bound_diffusion:  # A13a.3.4: the explicit diffusion bound
        raise ValueError(f"dt = {dt} s is above the diffusion bound {bound_diffusion} s (A13a.3.4)")
    inflow = [state.u[0][j] for j in range(ny)]
    us, vs = _predict(state.u, state.v, nx, ny, h, state.nu, state.g, dt, inflow)
    b = _cell_divergence(us, vs, nx, ny, h)
    phi = [row[:] for row in state.phi]
    _poisson(b, phi, nx, ny, h)
    u, v = _correct(us, vs, phi, nx, ny, h, inflow)
    return ChannelState(
        nx,
        ny,
        h,
        state.nu,
        state.g,
        state.height,
        u,
        v,
        phi,
        state.time + dt,
        state.steps + 1,
        False,
    )


def rate(old, new, dt):
    """The largest rate of change of a face velocity from old to new over dt, in m/s^2 (A13a.3.1)."""
    worst = 0.0
    for i in range(new.nx + 1):
        for j in range(new.ny):
            worst = max(worst, abs(new.u[i][j] - old.u[i][j]))
    for i in range(new.nx):
        for j in range(new.ny + 1):
            worst = max(worst, abs(new.v[i][j] - old.v[i][j]))
    return worst / dt


def run_to_steady(nx, ny, nu, g, height=1.0, tolerance=STEADY_TOLERANCE, max_time=None):
    """The channel from rest, stepped until the largest rate of change of a face velocity is at or below the
    tolerance (A13a.3.1), or until max_time (MAX_TIME_VISCOUS viscous times by default)."""
    if max_time is None:
        max_time = MAX_TIME_VISCOUS * height * height / nu
    state = start(nx, ny, nu, g, height)
    dt = stable_time_step(nx, ny, nu, g, height)
    while state.time < max_time:
        new = step(state, dt)
        steady = rate(state, new, dt) <= tolerance  # A13a.3.1: the steady criterion
        state = new
        if steady:
            state.steady = True
            break
    return state


def profile_at(state, i):
    """u at the row centres of the face column i, in m/s (A13a.3.1)."""
    return [state.u[i][j] for j in range(state.ny)]


def flow_rate(state, i):
    """The flux through the face column i per unit depth, sum over the rows of u h, in m^2/s (A13a.3.1)."""
    return sum(state.u[i][j] for j in range(state.ny)) * state.h


def max_divergence(state):
    """The largest magnitude of the discrete divergence of the state's faces over the cells, in 1/s (A13a.3.1).
    The projection leaves it at the solver's residual, since the outflow's Dirichlet ghost is in the solve.
    """
    nx, ny, h = state.nx, state.ny, state.h
    return max(
        abs(state.u[i + 1][j] - state.u[i][j] + state.v[i][j + 1] - state.v[i][j]) / h
        for i in range(nx)
        for j in range(ny)
    )
