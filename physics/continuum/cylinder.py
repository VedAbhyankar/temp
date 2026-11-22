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

TIER = (13, "a")  # the tier that introduced this module

import math

from physics.continuum import channel

STEADY_TOLERANCE = 1e-4  # m/s^2: the largest face-velocity rate at steady state (A13a.5.1); the runs have G = 1 m/s^2
PRESSURE_TOLERANCE = channel.PRESSURE_TOLERANCE
MAX_ITERATIONS = 5000  # A13a.5.5: conjugate-gradient iterations before the solver refuses (sprint 2)
MAX_TIME_VISCOUS = channel.MAX_TIME_VISCOUS
GAMMA_TERMS = 1000  # A13a.5.3: the terms n of H_n in the Euler-Maclaurin expansion for gamma
GAMMA_BOUND = 1e-14  # A13a.5.3: the largest error of the computed gamma, its rounding in the sum of 1000 terms


class BodyState:
    """The channel with a body after a run: the faces u[i][j], v[i][j] as in ChannelState (A13a.3.1), phi = dt p at
    the cell centres, the mask solid[i][j] (True inside the body), the step dt, the time, the step count and the
    steady flag (A13a.5.1)."""

    def __init__(self, nx, ny, h, nu, g, height, u, v, phi, solid, dt, time, steps, steady, cg=(0, 0.0)):
        self.nx, self.ny, self.h, self.nu, self.g, self.height = nx, ny, h, nu, g, height
        self.u, self.v, self.phi, self.solid = u, v, phi, solid
        self.dt, self.time, self.steps, self.steady = dt, time, steps, steady
        self.cg_iterations, self.cg_residual = cg  # the last step's conjugate-gradient count and largest residual


def euler_gamma():
    """Euler's constant gamma from the Euler-Maclaurin expansion of H_n at n = GAMMA_TERMS: H_n - ln n - 1/2n + 1/12n^2 - 1/120n^4
    (the first omitted term is 1/(252 n^6), 4e-21 at n = 1000; the rest of GAMMA_BOUND is the rounding),
    with its error bound GAMMA_BOUND (A13a.5.3). The sum is taken with math.fsum."""
    n = GAMMA_TERMS
    harmonic = math.fsum(1.0 / k for k in range(1, n + 1))
    value = harmonic - math.log(n) - 1.0 / (2 * n) + 1.0 / (12 * n * n) - 1.0 / (120 * n**4)
    return value, GAMMA_BOUND


def lamb_coefficient(re):
    """Lamb's drag coefficient per unit length of a cylinder in an unbounded uniform flow at Reynolds number re, from the
    stream-function solution with its logarithm (A13a.5.3): C_D = 8 pi / (re (1/2 - gamma - ln(re / 8))). It is positive
    only below LAMB_LIMIT; above it the formula is refused. It is the leading term in the small parameter
    epsilon = 1 / (1/2 - gamma - ln(re / 8)) (lamb_parameter), which passes one at re = 8 exp(-1/2 - gamma), about 2.72."""
    if re <= 0.0:  # A13a.5.3: a Reynolds number above zero
        raise ValueError(f"Lamb's formula needs a Reynolds number above zero, not {re}")
    gamma = euler_gamma()[0]
    denominator = re * (0.5 - gamma - math.log(re / 8.0))
    if denominator <= 0.0:  # A13a.5.3: the formula's denominator changes sign at LAMB_LIMIT
        raise ValueError(f"Lamb's formula is refused at Re = {re}, above its limit {lamb_limit()} (A13a.5.3)")
    return 8.0 * math.pi / denominator


def lamb_parameter(re):
    """epsilon = 1 / (1/2 - gamma - ln(re / 8)), the small parameter of Lamb's expansion (A13a.5.3): 0.37 at Re 0.5,
    0.50 at Re 1, 0.76 at Re 2 and 2.55 at Re 5. Above one the leading term is outside its range; the next term's
    coefficient is to read (Proudman and Pearson 1957), so no finer bound is drawn."""
    return 1.0 / (0.5 - euler_gamma()[0] - math.log(re / 8.0))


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


def _solve_cg(rhs, diag, nbrs, h2, x, max_iterations):
    """Conjugate gradient on A x = rhs, with A x = (diag x - sum of the neighbours' x) / h2, the symmetric positive
    definite masked Laplacian's negative (A13a.5.5). x is the warm start, returned in place with the iteration count;
    refuses unless the largest residual reaches PRESSURE_TOLERANCE within max_iterations."""
    n = len(rhs)

    def apply(vec):
        return [(diag[k] * vec[k] - sum(vec[m] for m in nbrs[k])) / h2 for k in range(n)]

    ax = apply(x)
    r = [rhs[k] - ax[k] for k in range(n)]
    p = r[:]
    rr = math.fsum(v * v for v in r)
    for iteration in range(1, max_iterations + 1):
        if max(abs(v) for v in r) <= PRESSURE_TOLERANCE:
            return iteration - 1, max(abs(v) for v in r)
        ap = apply(p)
        alpha = rr / math.fsum(p[k] * ap[k] for k in range(n))
        for k in range(n):
            x[k] += alpha * p[k]
            r[k] -= alpha * ap[k]
        rr_new = math.fsum(v * v for v in r)
        beta = rr_new / rr
        p = [r[k] + beta * p[k] for k in range(n)]
        rr = rr_new
    if max(abs(v) for v in r) <= PRESSURE_TOLERANCE:
        return max_iterations, max(abs(v) for v in r)
    raise ValueError(f"the body's pressure did not reach the tolerance in {max_iterations} iterations (A13a.5.5)")


def _poisson(b, phi, fluid, cells, nx, ny, h):
    """Solves lap phi = b on the fluid cells by conjugate gradient, warm-started from phi, to PRESSURE_TOLERANCE, as the
    residual's largest magnitude in the cells (A13a.5.5). Each fluid cell has k fluid neighbours and d = 1 at the outflow,
    so its diagonal is k + 2 d and its off-diagonal entries -1 (the Neumann and Dirichlet ghosts of A13a.3.1)."""
    index = {cell: k for k, cell in enumerate(cells)}
    diag, nbrs, rhs, x = [], [], [], []
    for i, j in cells:
        nb = [index[(ni, nj)] for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
              if (ni, nj) in index]
        d = 1 if i == nx - 1 else 0
        diag.append(float(len(nb) + 2 * d))
        nbrs.append(nb)
        rhs.append(-b[i][j])  # A x = -lap-of-phi's right side: A phi = -b
        x.append(phi[i][j])
    iterations, residual = _solve_cg(rhs, diag, nbrs, h * h, x, MAX_ITERATIONS)
    for k, (i, j) in enumerate(cells):
        phi[i][j] = x[k]
    return iterations, residual


def _correct(us, vs, phi, bu, bv, inflow, nx, ny, h):
    """The velocity minus the gradient of phi on the live faces, zero on the blocked ones (A13a.5.1, A13a.3.1)."""
    u = [[0.0] * ny for _ in range(nx + 1)]
    v = [[0.0] * (ny + 1) for _ in range(nx)]
    for j in range(ny):
        if not bu[0][j]:
            u[0][j] = inflow[j]
        if not bu[nx][j]:
            u[nx][j] = us[nx][j] - (0.0 - phi[nx - 1][j]) / (0.5 * h)  # A13a.5.1: phi = 0 on the face, half a place away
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
    cg = _poisson(b, phi, fluid, cells, nx, ny, h)
    u, v = _correct(us, vs, phi, bu, bv, inflow, nx, ny, h)
    return BodyState(
        nx, ny, h, state.nu, state.g, state.height, u, v, phi, state.solid, dt, state.time + dt, state.steps + 1, False, cg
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


def richardson_limit(coarse, fine, ratio=2.0, order=1.0):
    """The grid limit of a quantity computed at two grid spacings whose ratio is `ratio`, for an error of the given
    order: fine + (fine - coarse) / (ratio^order - 1), with the error estimate |fine - coarse| / (ratio^order - 1)
    (A13a.5.6, Richardson 1911). The order is an assumption: the staircase is first order at the body."""
    if ratio <= 1.0 or order <= 0.0:
        raise ValueError(f"Richardson's limit needs a ratio above one and an order above zero, not {ratio}, {order}")
    factor = ratio**order - 1.0
    return fine + (fine - coarse) / factor, abs(fine - coarse) / factor


def extrapolate_to_zero(xs, ys):
    """The value at x = 0 of the polynomial through the points (xs, ys), by Lagrange's formula (A13a.5.7). With two
    points it is linear, with three quadratic; the form is a labelled choice, with no wall theory behind it."""
    if len(xs) != len(ys) or len(set(xs)) != len(xs):
        raise ValueError("the points need distinct abscissae, one ordinate for each (A13a.5.7)")
    total = 0.0
    for k, (xk, yk) in enumerate(zip(xs, ys)):
        weight = 1.0
        for m, xm in enumerate(xs):
            if m != k:
                weight *= (0.0 - xm) / (xk - xm)
        total += yk * weight
    return total
