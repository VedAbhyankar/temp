"""Tier 13a.1: advection of a dye by a uniform current, on a periodic grid.

The dye is the field c(x, t) of 13a.0, now carried by a current of speed u. Its conservation
law, with the flux J = u c through each place's face, is

    dc/dt + d(u c)/dx = 0,

so the dye moves downstream at u without changing its shape in the exact solution. The grid is
periodic: the dye leaving one end enters the other (A13a.1.2).

The scheme is first-order upwind in flux form. Each face between places i and i + 1 carries the
flux taken from its upstream side, F = u c_i for u >= 0 and F = u c_{i+1} for u < 0, and each
place changes by the difference of its two faces:

    c_i' = c_i - (dt / dx) (F_{i+1/2} - F_{i-1/2}).

The flux form telescopes on a periodic grid, so the sum of c_i dx is conserved to rounding for
any step taken. The amplification factor of the mode of wavenumber k is g = 1 - C (1 - e^{-i k dx}),
so |g|^2 = 1 - 2 C (1 - C) (1 - cos k dx): every mode is damped or held only for C at or below one.
Above it the highest mode, where k dx = pi, has |g| = |1 - 2C| > 1 and grows, so the step is
refused (A13a.1.1).

Numerical diffusion (a labelled estimate, from the modified equation). The upwind step's modified equation to
first order in dx is c_t + u c_x = D_num c_xx + O(dx^2), with D_num = u dx (1 - C) / 2. It is an
artificial diffusion added to the physical one, which is zero here. At C = 1 it vanishes and the
step is an exact shift by one place. The tests measure the variance's growth against 2 D_num.

Plain floats and the math module only, as in the rest of engine/.
"""

TIER = (13, "a")  # the tier that introduced this module

from physics.continuum.diffusion import crank_nicolson_step, diffusion_number

# The Courant bound's tolerance: C computed in floats can exceed one by a few ulps when dt is
# taken as exactly dx / |u|, so the bound is checked with this slack and no more (A13a.1.1).
CFL_TOLERANCE = 1e-12


def courant_number(u, dt, dx):
    """C = |u| dt / dx, the fraction of a place that the current crosses in one step (A13a.1.1)."""
    if dt <= 0.0 or dx <= 0.0:  # A13a.1.1: a step and a spacing above zero
        raise ValueError(f"a time step and a spacing above zero, not {dt}, {dx}")
    return abs(u) * dt / dx


def upwind_step(c, u, dx, dt):
    """One first-order upwind step in flux form on the periodic grid c, the current u constant.
    Refused above a Courant number of one (A13a.1.1)."""
    n = len(c)
    if n < 2:  # A13a.0.1: a grid of two or more places
        raise ValueError(f"a grid of two or more places, not {n}")
    courant = courant_number(u, dt, dx)
    if courant > 1.0 + CFL_TOLERANCE:  # A13a.1.1: the Courant number |u| dt / dx at most one
        raise ValueError(f"the upwind step is stable only for |u| dt / dx <= 1, not {courant}")
    # F[i] is the flux through the face between places i and i + 1, taken from the upstream place.
    flux = [u * c[i] if u >= 0.0 else u * c[(i + 1) % n] for i in range(n)]  # A13a.1.2: the seam's face wraps
    ratio = dt / dx
    return [c[i] - ratio * (flux[i] - flux[i - 1]) for i in range(n)]  # A13a.1.2: flux[-1] wraps to the first place


def run(c, u, dx, dt, steps):
    """Advance the periodic grid c by steps of dt under the current u, each step checked against
    the Courant bound (A13a.1.1)."""
    for _ in range(steps):
        c = upwind_step(c, u, dx, dt)
    return c


def split_step(c, u, diffusivity, dx, dt):
    """One split step: the upwind advection by u for dt, then the Crank-Nicolson diffusion by D
    for dt (A13a.1.3). Lie splitting of the two exact flows has the local error (dt^2/2) [A, B] per step,
    that is (dt/2) [A, B] per unit time, where A = -u d/dx and B = D d2/dx2; the two commute with constant coefficients, so in the
    continuum that error is zero and what remains is the two sub-steps' own truncation: first
    order from the upwind step, second from Crank-Nicolson (labelled estimate)."""
    advected = upwind_step(c, u, dx, dt)
    return crank_nicolson_step(advected, diffusion_number(diffusivity, dt, dx))  # A13a.1.3: one of each, in turn
