"""Tier 13a.0: diffusion of a dye on a grid of concentrations.

The dye is a field c(x, t) held at the places x_i of a uniform grid, a list of floats; no
molecule is followed (A13a.0.1). Fick's law, J = -D dc/dx with D constant, and the
conservation of the dye give the diffusion equation

    dc/dt = D d2c/dx2                                                       (A13a.0.2)

whose solution from a point release, c = M exp(-x^2 / (4 D t)) / sqrt(4 pi D t), is the
Gaussian profile of the closed form in gaussian().

Two schemes, both with no flux through the ends of the grid (each end's ghost place mirrors
its neighbour, so the dye neither leaves nor enters):

  explicit (FTCS): c_i' = c_i + r (c_{i+1} - 2 c_i + c_{i-1}), r = D dt / dx^2. Its amplification
      factor for the mode of wavenumber k is 1 - 4 r sin^2(k dx / 2), which stays within
      [-1, 1] only for r <= 1/2: dt <= dx^2 / (2 D) (A13a.0.3). Truncation error O(dt) + O(dx^2).

  Crank-Nicolson: the average of the explicit and the implicit scheme,
      (I - r/2 L) c' = (I + r/2 L) c,
  L the no-flux second difference. Its amplification factor (1 - 2 r s)/(1 + 2 r s), s = sin^2
  (k dx / 2), has modulus at most 1 for every r > 0 (A13a.0.4). Truncation error O(dt^2) +
  O(dx^2), so at a fixed r (dt tied to dx) it is second order in dx (A13a.0.5).

Plain floats and the math module only: the layer's rule against numpy, which holds in the
whole of engine/. Derivation: docs/notes/tier_notes/tier13a.md, "The dye that is not followed".
"""

TIER = (13, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import PRECONDITION, enforce

POSITIVE = "positive"  # our universe's diffusivity: D above zero, heat runs forward (A13a.0.2)
SIGNS = (POSITIVE, "either")  # the rules a universe may bend A13a.0.2 to: "either" admits D below zero too


def positions(count, dx):
    """The grid's places, centred on zero: x_i = (i - (count - 1) / 2) dx."""
    if count < 2 or dx <= 0.0:  # A13a.0.1: a grid of two or more places, spaced above zero
        raise ValueError(f"a grid of two or more places and a spacing above zero, not {count}, {dx}")
    mid = (count - 1) / 2.0
    return [(i - mid) * dx for i in range(count)]


def checked_signs(signs):
    """The signs a diffusivity may take: "positive" in our universe, else "either" (A13a.0.2)."""
    enforce("A13a.0.2", signs in SIGNS,  # a setting outside the list names no rule
            f"the signs a diffusivity may take are one of {SIGNS}, not {signs!r}", ValueError)  # fmt: skip
    return signs


def checked_diffusivity(diffusivity, signs=POSITIVE):
    """D as the universe has A13a.0.2: above zero in ours; nonzero, of either sign, where it is bent. D below zero is
    the backward heat equation dc/dt = -|D| d2c/dx2, whose mode of wavenumber k grows as exp(|D| k^2 t)."""
    checked_signs(signs)
    holds = diffusivity > 0.0 if signs == POSITIVE else diffusivity != 0.0  # A13a.0.2, as the universe has it
    enforce("A13a.0.2", holds, f"a diffusivity {'above zero' if signs == POSITIVE else 'not zero'}, not {diffusivity}",
            ValueError, lift=PRECONDITION)  # fmt: skip
    return diffusivity


def gaussian(x, diffusivity, t, mass=1.0):
    """c(x, t) = M exp(-x^2 / (4 D t)) / sqrt(4 pi D t): a point release of mass M at x = 0
    at t = 0, in an unbounded line (A13a.0.2)."""
    if diffusivity <= 0.0 or t <= 0.0:  # A13a.0.2: D above zero, read after the release
        raise ValueError(f"a diffusivity and a time above zero, not {diffusivity}, {t}")
    variance = 4.0 * diffusivity * t
    return mass * math.exp(-x * x / variance) / math.sqrt(math.pi * variance)


def diffusion_number(diffusivity, dt, dx, signs=POSITIVE):
    """r = D dt / dx^2: the one dimensionless number the two schemes depend on (A13a.0.2). Below zero where the
    universe bends A13a.0.2 to a diffusivity of either sign."""
    checked_diffusivity(diffusivity, signs)  # A13a.0.2, as the universe has it
    if dt <= 0.0 or dx <= 0.0:  # A13a.0.1: a step and a spacing above zero
        raise ValueError(f"a time step and spacing above zero, not {dt}, {dx}")
    return diffusivity * dt / (dx * dx)


def largest_stable_time_step(diffusivity, dx, signs=POSITIVE):
    """dt <= dx^2 / (2 |D|): the explicit scheme's bound, the largest |r| = 1/2 (A13a.0.3)."""
    checked_diffusivity(diffusivity, signs)  # A13a.0.2, as the universe has it
    if dx <= 0.0:  # A13a.0.3
        raise ValueError(f"a spacing above zero, not {dx}")
    return dx * dx / (2.0 * abs(diffusivity))


def _neighbours(c, i):
    """The two neighbours of place i, the ghost of an end mirroring the end (A13a.0.1)."""
    left = c[i - 1] if i > 0 else c[0]
    right = c[i + 1] if i < len(c) - 1 else c[-1]
    return left, right


def explicit_step(c, r, signs=POSITIVE):
    """One step of the explicit scheme, FTCS, for the grid c at the diffusion number r.
    Refused past the stability bound, r > 1/2 (A13a.0.3). Where the universe bends A13a.0.2 to either sign, r below
    zero is taken to |r| <= 1/2: the amplification factor 1 - 4 r sin^2(k dx / 2) is then above one for every
    mode, the step grows the data by at most the factor 3 and the run is the backward heat equation."""
    checked_signs(signs)
    holds = 0.0 < r <= 0.5 if signs == POSITIVE else 0.0 < abs(r) <= 0.5  # A13a.0.3, as A13a.0.2 has it
    enforce("A13a.0.3", holds, f"the explicit scheme is stable only for 0 < {'r' if signs == POSITIVE else '|r|'} <= 1/2, "
            f"not {r}", ValueError, lift=PRECONDITION)  # fmt: skip
    out = []
    for i in range(len(c)):
        left, right = _neighbours(c, i)
        out.append(c[i] + r * (right - 2.0 * c[i] + left))
    return out


def crank_nicolson_step(c, r):
    """One step of Crank-Nicolson at the diffusion number r > 0. Any r is allowed: the scheme
    is unconditionally stable for diffusion (A13a.0.4)."""
    if r <= 0.0:  # A13a.0.4: a positive diffusion number
        raise ValueError(f"the diffusion number must be above zero, not {r}")
    rhs = []
    for i in range(len(c)):
        left, right = _neighbours(c, i)
        rhs.append(c[i] + 0.5 * r * (right - 2.0 * c[i] + left))
    return _solve_tridiagonal(rhs, r)


def _solve_tridiagonal(d, r):
    """Thomas's algorithm for the implicit half: sub- and super-diagonals -r/2, diagonal
    1 + r inside and 1 + r/2 at the two ends, where the no-flux ghost halves the neighbour's
    coefficient. Its diagonal dominance keeps every pivot positive (A13a.0.4)."""
    n = len(d)
    if n < 2:  # A13a.0.1
        raise ValueError(f"a system of two or more places, not {n}")
    half = 0.5 * r
    diagonal = [1.0 + r] * n
    diagonal[0] = diagonal[-1] = 1.0 + half
    sub = -half
    sup = -half
    cp = [0.0] * n
    dp = [0.0] * n
    cp[0] = sup / diagonal[0]
    dp[0] = d[0] / diagonal[0]
    for i in range(1, n):
        denominator = diagonal[i] - sub * cp[i - 1]
        cp[i] = sup / denominator if i < n - 1 else 0.0
        dp[i] = (d[i] - sub * dp[i - 1]) / denominator
    x = [0.0] * n
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


STEPS = {"explicit": explicit_step, "crank_nicolson": crank_nicolson_step}


def run(c, diffusivity, dx, dt, steps, scheme="crank_nicolson", signs=POSITIVE):
    """Advance the grid c by steps of dt under the named scheme, the diffusion number fixed
    from D, dx and dt (A13a.0.2). `signs` is the universe's A13a.0.2; Crank-Nicolson keeps r above zero
    (A13a.0.4) in every universe."""
    if scheme not in STEPS:  # A13a.0.5: the schemes named here, no others
        raise ValueError(f"a scheme of {sorted(STEPS)}, not {scheme!r}")
    r = diffusion_number(diffusivity, dt, dx, signs)
    advance = STEPS[scheme]
    for _ in range(steps):
        c = advance(c, r, signs) if scheme == "explicit" else advance(c, r)
    return c


def mass(c, dx):
    """The dye's total, sum c_i dx: the quantity no-flux ends conserve (A13a.0.1)."""
    return math.fsum(c) * dx


def peak_relative_error(c, exact):
    """max |c_i - exact_i| over the grid, divided by the exact peak: the profile's error in
    the units of its own height (A13a.0.5)."""
    if len(c) != len(exact):  # A13a.0.1
        raise ValueError(f"two profiles of one grid, not {len(c)} and {len(exact)} places")
    peak = max(abs(e) for e in exact)
    return max(abs(a - b) for a, b in zip(c, exact)) / peak


def observed_order(error_coarse, error_fine):
    """p = log2(E(dx) / E(dx/2)), the order estimated from halving the spacing (A13a.0.5)."""
    if error_coarse <= 0.0 or error_fine <= 0.0:  # A13a.0.5
        raise ValueError(f"errors above zero, not {error_coarse}, {error_fine}")
    return math.log2(error_coarse / error_fine)
