"""Tier 13a.5 (phase A slice 25): a solid cylinder in the channel of 13a.3, its drag, and Lamb's formula at low Re.

The body is a disc of diameter D masked out of the channel's cells (A13a.5.1): a cell is solid when its centre lies
inside the disc. Faces that touch a solid cell are blocked: their normal velocity is zero, and the pressure solve takes
the Neumann condition across them. A velocity's tangential neighbour across a solid face takes the no-slip ghost,
the negative of the velocity itself, as the walls of 13a.2.2 do. The projection is 13a.3's (Chorin 1968), the body
force G drives the flow, and the steady state holds the drag.

The drag is the momentum balance on a control volume: the box of the cells from column ia to column ib, with the
body inside it (A13a.5.2). At steady state the force the fluid exerts on the body is the body force on the fluid in
the box, less the momentum flux and the normal stress through its two planes and the shear through its two walls. The
surface of the body is never touched: the staircase is coarse, and the normal stress and shear on it are the
least-accurate values of the grid, whereas the planes and walls lie in the fluid where the grid is smooth.

Lamb's formula (A13a.5.3) is the unbounded cylinder's drag at low Re = U D / nu, with U the free-stream speed. The
channel's walls are not in it: the blockage D / H is the model error of the comparison, carried beside each run.
"""

import math

from engine.tier13a_continuum import channel

STEADY_TOLERANCE = 1e-4  # m/s^2: the largest face-velocity rate at steady state (A13a.5.1); the runs have G = 1 m/s^2
PRESSURE_TOLERANCE = channel.PRESSURE_TOLERANCE
MAX_SWEEPS = channel.MAX_SWEEPS
SOR_OMEGA = channel.SOR_OMEGA
MAX_TIME_VISCOUS = channel.MAX_TIME_VISCOUS
GAMMA_TERMS = 1000  # A13a.5.3: the terms n of the Brent-McMillan series for gamma
GAMMA_BOUND = 1e-14  # A13a.5.3: the largest error of the computed gamma, its rounding in the sum of 1000 terms


class BodyState:
    """The channel with a body after a run: the faces u[i][j], v[i][j] as in ChannelState (A13a.3.1), phi = dt p at
    the cell centres, the mask solid[i][j] (True inside the body), the step dt, the time, the step count and the
    steady flag (A13a.5.1)."""

    def __init__(self, nx, ny, h, nu, g, height, u, v, phi, solid, dt, time, steps, steady):
        self.nx, self.ny, self.h, self.nu, self.g, self.height = nx, ny, h, nu, g, height
        self.u, self.v, self.phi, self.solid = u, v, phi, solid
        self.dt, self.time, self.steps, self.steady = dt, time, steps, steady


def euler_gamma():
    """Euler's constant gamma from the Brent-McMillan series at n = GAMMA_TERMS: H_n - ln n - 1/2n + 1/12n^2 - 1/120n^4,
    with its error bound GAMMA_BOUND (A13a.5.3). The sum is taken with math.fsum."""
    n = GAMMA_TERMS
    harmonic = math.fsum(1.0 / k for k in range(1, n + 1))
    value = harmonic - math.log(n) - 1.0 / (2 * n) + 1.0 / (12 * n * n) - 1.0 / (120 * n**4)
    return value, GAMMA_BOUND


def lamb_coefficient(re):
    """Lamb's drag coefficient per unit length of a cylinder in an unbounded uniform flow at Reynolds number re, from the
    stream-function solution with its logarithm (A13a.5.3): C_D = 8 pi / (re (1/2 - gamma - ln(re / 8))). It is positive
    only below LAMB_LIMIT; above it the formula is refused."""
    if re <= 0.0:  # A13a.5.3: a Reynolds number above zero
        raise ValueError(f"Lamb's formula needs a Reynolds number above zero, not {re}")
    gamma = euler_gamma()[0]
    denominator = re * (0.5 - gamma - math.log(re / 8.0))
    if denominator <= 0.0:  # A13a.5.3: the formula's denominator changes sign at LAMB_LIMIT
        raise ValueError(f"Lamb's formula is refused at Re = {re}, above its limit {lamb_limit()} (A13a.5.3)")
    return 8.0 * math.pi / denominator


def lamb_limit():
    """The Reynolds number above which Lamb's denominator is not positive: 8 exp(1/2 - gamma) (A13a.5.3)."""
    return 8.0 * math.exp(0.5 - euler_gamma()[0])


def drag_coefficient(force, speed, diameter):
    """C_D = F / (1/2 rho U^2 D) per unit length, with the density one (A13a.5.2): the force per unit density over U^2 D / 2."""
    return force / (0.5 * speed * speed * diameter)


def reynolds(speed, diameter, nu):
    """Re = U D / nu, the dimensionless group of the body (A13a.5.3)."""
    return speed * diameter / nu


def undisturbed_mean_speed(g, height, nu):
    """The mean speed U = G H^2 / (12 nu) of the body-free channel's parabola, two thirds of its centre speed (A13a.5.2)."""
    return g * height * height / (12.0 * nu)


def solid_mask(nx, ny, h, centre, radius):
    """The cells whose centre lies inside the disc of the given centre and radius: mask[i][j] True for solid (A13a.5.1)."""
    cx, cy = centre
    r2 = radius * radius
    return [[((i + 0.5) * h - cx) ** 2 + ((j + 0.5) * h - cy) ** 2 < r2 for j in range(ny)] for i in range(nx)]


def staircase_diameter_error(mask, h, diameter):
    """The relative error of the masked body's diameter, 2 sqrt(A / pi) / D - 1, with A the masked area (A13a.5.1)."""
    area = sum(row.count(True) for row in mask) * h * h
    return 2.0 * math.sqrt(area / math.pi) / diameter - 1.0


def _faces(solid, nx, ny):
    """The blocked faces: a u-face between two cells, one of them solid, and a v-face likewise, the top and bottom walls
    blocked for v (A13a.5.1)."""
    bu = [
        [(i > 0 and solid[i - 1][j]) or (i < nx and solid[i][j]) for j in range(ny)] for i in range(nx + 1)
    ]
    bv = [
        [j == 0 or j == ny or solid[i][j - 1] or solid[i][j] for j in range(ny + 1)] for i in range(nx)
    ]
    return bu, bv


def _u_wall(solid, nx, ny, i, j, dj):
    """True when the u-face's neighbour across a horizontal boundary, one row away by dj, lies at a wall or a body:
    the no-slip ghost applies there (A13a.5.1). Rows outside the channel are walls."""
    r = j + dj
    if r < 0 or r >= ny:
        return True
    return any(0 <= ci < nx and solid[ci][r] for ci in (i - 1, i))


def _v_wall(solid, ny, c, j):
    """True when the v-face at column c, row j lies across a vertical boundary from a body cell: the ghost applies."""
    return any(0 <= rr < ny and solid[c][rr] for rr in (j - 1, j))


def _predict(state, bu, bv, dt, inflow):
    """u* and v* on the faces: upwind advection, explicit diffusion and the body force, the blocked faces zero, the
    tangential ghosts at walls and bodies (A13a.5.1, A13a.3.1)."""
    nx, ny, h, nu, g = state.nx, state.ny, state.h, state.nu, state.g
    u, v, sol = state.u, state.v, state.solid
    h2 = h * h
    us = [[0.0] * ny for _ in range(nx + 1)]
    vs = [[0.0] * (ny + 1) for _ in range(nx)]
    for j in range(ny):
        if not bu[0][j]:
            us[0][j] = inflow[j]  # A13a.3.1: the inflow stays at its profile
        if not bu[nx][j]:
            us[nx][j] = u[nx - 1][j]  # A13a.3.1: zero gradient at the outflow
    for i in range(1, nx):
        for j in range(ny):
            if bu[i][j]:
                continue
            c = u[i][j]
            va = 0.25 * (v[i - 1][j] + v[i - 1][j + 1] + v[i][j] + v[i][j + 1])
            dudx = (c - u[i - 1][j]) / h if c >= 0.0 else (u[i + 1][j] - c) / h
            up = -c if _u_wall(sol, nx, ny, i, j, 1) else u[i][j + 1]  # A13a.5.1: no slip at a wall or body
            down = -c if _u_wall(sol, nx, ny, i, j, -1) else u[i][j - 1]
            dudy = (c - down) / h if va >= 0.0 else (up - c) / h
            lap = (u[i + 1][j] + u[i - 1][j] - 2.0 * c) / h2 + (up + down - 2.0 * c) / h2
            us[i][j] = c + dt * (nu * lap - (c * dudx + va * dudy) + g)  # A13a.3.2: the body force G
    for i in range(nx):
        for j in range(1, ny):
            if bv[i][j]:
                continue
            c = v[i][j]
            ua = 0.25 * (u[i][j - 1] + u[i + 1][j - 1] + u[i][j] + u[i + 1][j])
            if i - 1 < 0:  # A13a.3.1: the open end takes the zero-gradient ghost
                vl = v[0][j]
            else:
                vl = -c if _v_wall(sol, ny, i - 1, j) else v[i - 1][j]
            if i + 1 >= nx:
                vr = v[nx - 1][j]
            else:
                vr = -c if _v_wall(sol, ny, i + 1, j) else v[i + 1][j]
            dvdx = (c - vl) / h if ua >= 0.0 else (vr - c) / h
            dvdy = (c - v[i][j - 1]) / h if c >= 0.0 else (v[i][j + 1] - c) / h
            lap = (vr + vl - 2.0 * c) / h2 + (v[i][j + 1] + v[i][j - 1] - 2.0 * c) / h2
            vs[i][j] = c + dt * (nu * lap - (ua * dvdx + c * dvdy))
    return us, vs


def _neighbours(fluid, i, j, nx, ny):
    """The sum s of the fluid neighbours' phi, their number k, and d = 1 at the outflow, where phi is zero on the face
    (A13a.3.1); a solid neighbour is not a neighbour, so the Neumann condition holds across the body (A13a.5.1)."""
    return [(ni, nj) for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= ni < nx and 0 <= nj < ny and fluid[ni][nj]]


def _poisson(b, phi, fluid, cells, nx, ny, h):
    """Solves lap phi = b on the fluid cells by SOR, warm-started, to PRESSURE_TOLERANCE, refusing to return otherwise
    (A13a.3.1, A13a.5.1)."""
    h2 = h * h

    def stencil(i, j):
        nb = _neighbours(fluid, i, j, nx, ny)
        s = sum(phi[ni][nj] for ni, nj in nb)
        d = 1 if i == nx - 1 else 0
        return s, len(nb), d

    for sweep in range(1, MAX_SWEEPS + 1):
        for i, j in cells:
            s, k, d = stencil(i, j)
            gs = (s - h2 * b[i][j]) / (k + 2 * d)
            phi[i][j] += SOR_OMEGA * (gs - phi[i][j])
        if sweep % 4 == 0:
            worst = 0.0
            for i, j in cells:
                s, k, d = stencil(i, j)
                worst = max(worst, abs(b[i][j] - (s - (k + 2 * d) * phi[i][j]) / h2))
            if worst <= PRESSURE_TOLERANCE:
                return sweep
    raise ValueError(f"the body's pressure did not reach the tolerance in {MAX_SWEEPS} sweeps (A13a.3.1)")


def _correct(us, vs, phi, bu, bv, inflow, nx, ny, h):
    """The velocity minus the gradient of phi on the live faces, zero on the blocked ones (A13a.5.1, A13a.3.1)."""
    u = [[0.0] * ny for _ in range(nx + 1)]
    v = [[0.0] * (ny + 1) for _ in range(nx)]
    for j in range(ny):
        if not bu[0][j]:
            u[0][j] = inflow[j]
        if not bu[nx][j]:
            u[nx][j] = us[nx][j] - (0.0 - phi[nx - 1][j]) / h  # A13a.3.1: phi = 0 beyond the outflow
    for i in range(1, nx):
        for j in range(ny):
            if not bu[i][j]:
                u[i][j] = us[i][j] - (phi[i][j] - phi[i - 1][j]) / h
    for i in range(nx):
        for j in range(1, ny):
            if not bv[i][j]:
                v[i][j] = vs[i][j] - (phi[i][j] - phi[i][j - 1]) / h
    return u, v


def step(state, dt):
    """One projection step of length dt past the body, warm-started from its phi, the old state left as it was. A dt
    above the explicit diffusion bound h^2 / (4 nu) is refused (A13a.5.4)."""
    nx, ny, h = state.nx, state.ny, state.h
    bound = h * h / (4.0 * state.nu)
    if dt > bound:  # A13a.5.4: the explicit diffusion bound of 13a.3
        raise ValueError(f"dt = {dt} s is above the diffusion bound {bound} s (A13a.5.4)")
    bu, bv = _faces(state.solid, nx, ny)
    fluid = [[not s for s in row] for row in state.solid]
    cells = [(i, j) for i in range(nx) for j in range(ny) if fluid[i][j]]
    inflow = [state.u[0][j] for j in range(ny)]
    us, vs = _predict(state, bu, bv, dt, inflow)
    b = [
        [
            (us[i + 1][j] - us[i][j] + vs[i][j + 1] - vs[i][j]) / h if fluid[i][j] else 0.0
            for j in range(ny)
        ]
        for i in range(nx)
    ]
    phi = [row[:] for row in state.phi]
    _poisson(b, phi, fluid, cells, nx, ny, h)
    u, v = _correct(us, vs, phi, bu, bv, inflow, nx, ny, h)
    return BodyState(
        nx, ny, h, state.nu, state.g, state.height, u, v, phi, state.solid, dt, state.time + dt, state.steps + 1, False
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


def start(nx, ny, nu, g, height=1.0, diameter=0.0, centre=None):
    """The channel with a body of the given diameter (0 for none) at the centre, the flow at its steady body-free profile
    everywhere (A13a.5.1). The body must lie clear of the inflow, the outflow and the walls (A13a.5.1)."""
    if nx < 2 or ny < 2:  # A13a.3.1: at least two places each way
        raise ValueError(f"a channel of two or more places each way, not {nx} by {ny}")
    if nu <= 0.0 or g <= 0.0 or height <= 0.0:  # A13a.3.2: a positive viscosity, body force and width
        raise ValueError("the channel needs a positive viscosity, body force and width (A13a.3.2)")
    if diameter < 0.0:
        raise ValueError(f"a body's diameter is not below zero, not {diameter} (A13a.5.1)")
    h = height / ny
    length = nx * h
    if centre is None:
        centre = (0.25 * length, 0.5 * height)
    solid = solid_mask(nx, ny, h, centre, 0.5 * diameter) if diameter > 0.0 else [[False] * ny for _ in range(nx)]
    if any(solid[0]) or any(solid[nx - 1]) or any(solid[i][0] or solid[i][ny - 1] for i in range(nx)):
        raise ValueError("the body reaches the inflow, the outflow or a wall; move it clear (A13a.5.1)")
    profile = channel.steady_profile(ny, h, nu, g)
    bu, bv = _faces(solid, nx, ny)
    u = [[0.0 if bu[i][j] else profile[j] for j in range(ny)] for i in range(nx + 1)]
    v = [[0.0] * (ny + 1) for _ in range(nx)]
    phi = [[0.0] * ny for _ in range(nx)]
    return BodyState(nx, ny, h, nu, g, height, u, v, phi, solid, None, 0.0, 0, False)


def run_to_steady(nx, ny, nu, g, height=1.0, diameter=0.0, centre=None, tolerance=STEADY_TOLERANCE, max_time=None):
    """The channel with its body, stepped until the largest face-velocity rate is at or below the tolerance (A13a.5.1),
    or until max_time (MAX_TIME_VISCOUS viscous times by default)."""
    if max_time is None:
        max_time = MAX_TIME_VISCOUS * height * height / nu
    state = start(nx, ny, nu, g, height, diameter, centre)
    dt = channel.stable_time_step(nx, ny, nu, g, height)  # A13a.3.4: the safety-scaled explicit bounds
    while state.time < max_time:
        new = step(state, dt)
        steady = rate(state, new, dt) <= tolerance
        state = new
        if steady:
            state.steady = True
            break
    return state


def drag(state, ia, ib):
    """The force the fluid exerts on the body in +x, per unit density, from the momentum balance on the box of columns
    ia to ib (A13a.5.2): the body force on the fluid in the box, less the x-momentum flux and normal stress through the
    planes at u-faces ia and ib, less the shear through the walls. p = phi / dt. The planes and walls must be clear of
    the body (A13a.5.2)."""
    nx, ny, h, nu, g, dt = state.nx, state.ny, state.h, state.nu, state.g, state.dt
    if dt is None:
        raise ValueError("the drag needs a state after a step (A13a.5.2)")
    if not (1 <= ia < ib <= nx - 1):  # A13a.5.2: the planes inside the channel, with a cell each side
        raise ValueError(f"the planes must lie inside the channel: columns {ia} and {ib} of {nx} (A13a.5.2)")
    for i in range(ia - 1, ib + 1):
        if any(state.solid[i]):
            if i in (ia - 1, ia, ib - 1, ib):
                raise ValueError(f"column {i} has a body cell beside a plane; move the planes (A13a.5.2)")
    u, phi, solid = state.u, state.phi, state.solid

    def plane(i):
        total = 0.0
        for j in range(ny):
            p = 0.5 * (phi[i - 1][j] + phi[i][j]) / dt  # the pressure on the face, from its two cells
            dudx = (u[i + 1][j] - u[i - 1][j]) / (2.0 * h)
            total += u[i][j] * u[i][j] - (-p + 2.0 * nu * dudx)  # the flux u^2 and the normal stress
        return h * total

    walls = 2.0 * nu * sum(u[i][0] + u[i][ny - 1] for i in range(ia, ib))  # the shear, the wall half a place away
    fluid_cells = sum(1 for i in range(ia, ib) for j in range(ny) if not solid[i][j])
    body_force = g * h * h * fluid_cells  # A13a.3.2: G per unit mass on the fluid in the box
    return body_force - (plane(ib) - plane(ia) + walls)


def max_divergence(state):
    """The largest magnitude of the discrete divergence over the fluid cells, in 1/s (A13a.5.1)."""
    nx, ny, h = state.nx, state.ny, state.h
    return max(
        abs(state.u[i + 1][j] - state.u[i][j] + state.v[i][j + 1] - state.v[i][j]) / h
        for i in range(nx)
        for j in range(ny)
        if not state.solid[i][j]
    )
