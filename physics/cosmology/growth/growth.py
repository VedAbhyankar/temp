"""Tier 18d - the linear growth of a small matter overdensity on Tier 18a's expansion (A18.7, A18.8, A18.10).

With delta the fractional overdensity of matter, sub-horizon and linear (delta << 1), the growth equation in cosmic time is

    delta'' + 2 H delta' - (3/2) Omega_m H0^2 (1+z)^3 delta = 0,

where ' is d/dt, H = H(z) is 18a's Friedmann rate, and Omega_m H0^2 (1+z)^3 = 4 pi G rho_m. Changing the variable to
x = ln a (d/dt = H d/dx) gives, with E = H/H0 and Omega_m(a) = Omega_m a^-3 / E^2,

    delta_xx + (2 + d ln E / dx) delta_x - (3/2) Omega_m(a) delta = 0,        d ln E / dx = (1/2) (d E^2/dx) / E^2,

with E^2 = Omega_r a^-4 + Omega_m a^-3 + Omega_k a^-2 + Omega_Lambda, the same densities as 18a (densities()). H0 cancels,
so the growth does not depend on the Hubble constant. Radiation is in E only: radiation's own perturbations are not
followed (A18.7).

The growing mode in matter domination is delta proportional to a; the start is delta = delta' = a_start there, which
is the growing mode of an Einstein-de Sitter universe. The solution is integrated with Tier 10's classical Runge-Kutta
of order 4 (rk4, A10.7 and its order), and the error is the step-doubling estimate |fine - coarse| / (2^4 - 1) (A18.10).
"""

TIER = (18, "d")  # the tier that introduced this module

import math

from physics.analytical.coordinates import State
from physics.analytical.integrators import rk4
from physics.cosmology.expansion.friedmann import densities, hubble

A_START = 1.0e-3  # the start, in matter domination: a_start Omega_m > Omega_r (A18.7 checks it)
STEPS = 2000  # RK4 steps across the whole range ln(a_start) to 0 (step-doubling halves them for the error)
REL_TOLERANCE = 1.0e-6  # A18.10: a growth factor whose integrator error exceeds this relative size is refused
RICHARDSON = 1.0 / (2**4 - 1)  # the error of the finer of two RK4 runs, from their difference (order 4)
GAMMA_LINDER = 0.55  # Linder 2005 (PRD 72, 043529): f = Omega_m(a)^gamma with gamma = 0.55 in LambdaCDM (to read)
BOX_SIGMAS = 3.0  # the box each range spans: 3 standard uncertainties either side (A0.40, docs/guides/data.md)


def _e_squared(a, om, ol, Or, ok):
    """E^2(a) and dE^2/dx, x = ln a, from 18a's four densities."""
    e2 = Or * a**-4 + om * a**-3 + ok * a**-2 + ol
    de2 = -4.0 * Or * a**-4 - 3.0 * om * a**-3 - 2.0 * ok * a**-2
    return e2, de2


def expansion_rate(a, om, *, Or=0.0, ok=None, ol=None):
    """E(a) = H(z)/H0 at z = 1/a - 1, from 18a's hubble() (A18.1): the expansion this growth runs on."""
    return hubble(1.0 / a - 1.0, 1.0, om, ol, Or, ok)


def omega_matter_of_a(a, om, *, Or=0.0, ok=None, ol=None):
    """Omega_m(a) = Omega_m a^-3 / E^2(a), the matter share of the expansion at a (A18.7)."""
    Or, om, ok, ol = densities(om, ol, Or, ok)
    e2, _ = _e_squared(a, om, ol, Or, ok)
    return om * a**-3 / e2


class _GrowthSystem:
    """The growth equation in x = ln a as a second-order system for Tier 10's rk4: q = [delta], q_dot = [d delta / d x]."""

    def __init__(self, om, ol, Or, ok):
        self.om, self.ol, self.Or, self.ok = om, ol, Or, ok

    def accelerations(self, q, v, t):
        a = math.exp(t)
        e2, de2 = _e_squared(a, self.om, self.ol, self.Or, self.ok)
        dln_e = 0.5 * de2 / e2  # d ln E / dx
        omega_a = self.om * a**-3 / e2  # Omega_m(a)
        return [-(2.0 + dln_e) * v[0] + 1.5 * omega_a * q[0]]


def _run(system, a_start, a_end, steps):
    """delta and d delta / d x at a_end from the growing mode at a_start, with `steps` RK4 steps (rk4, A10.7)."""
    x0, x1 = math.log(a_start), math.log(a_end)
    h = (x1 - x0) / steps
    state = State([a_start], [a_start], x0)
    for _ in range(steps):
        state = rk4(system, state, h)
    return state.q[0], state.q_dot[0]


def _check_start(a_start, om, Or):
    """A18.7: the start lies where matter dominates the expansion, a_start Omega_m > Omega_r, so the growing mode is delta ~ a."""
    if not (0.0 < a_start < 1.0) or a_start * om <= Or:
        raise ValueError(f"A18.7: the start a = {a_start} is not in matter domination (a Omega_m must exceed Omega_r)")


def _two_runs(system, a_end, a_start, steps):
    """The coarse run (n steps across the span, scaled from the whole range) and the fine run (2n), at a_end.
    The step count scales with the span so that every target has the same step size (A18.10)."""
    span = math.log(a_end) - math.log(a_start)
    n = max(2, math.ceil(steps * span / -math.log(a_start)))
    coarse = _run(system, a_start, a_end, n)
    fine = _run(system, a_start, a_end, 2 * n)
    return coarse, fine


def _relative_error(fine, coarse):
    """A18.10: the finer run's error from the two runs, relative to the fine value (order 4 by RICHARDSON)."""
    return abs(fine - coarse) * RICHARDSON


def growth_factor_with_error(a, om, *, Or=0.0, ok=None, ol=None, a_start=A_START, steps=STEPS):
    """(D(a), its error), D(1) = 1: the growth factor of 18a's expansion, from the growing mode at a_start (A18.7, A18.10).

    The error is the RK4 step-doubling estimate, relative to D, combined over the two integrations (to a and to 1);
    the start's own error is the separate sensitivity of initial_condition_sensitivity."""
    Or, om, ok, ol = densities(om, ol, Or, ok)
    _check_start(a_start, om, Or)
    system = _GrowthSystem(om, ol, Or, ok)
    (d_c, _), (d_f, _) = _two_runs(system, a, a_start, steps)
    (d1_c, _), (d1_f, _) = _two_runs(system, 1.0, a_start, steps)
    rel = math.hypot(_relative_error(d_f, d_c) / d_f, _relative_error(d1_f, d1_c) / d1_f)
    value = d_f / d1_f
    if rel > REL_TOLERANCE:  # A18.10
        raise ValueError(f"A18.10: the integrator's relative error {rel:.2e} exceeds the declared {REL_TOLERANCE:.0e}")
    return value, value * rel


def growth_factor(a, om, **kwargs):
    """D(a) with D(1) = 1 (A18.7); growth_factor_with_error gives the error beside it."""
    return growth_factor_with_error(a, om, **kwargs)[0]


def growth_rate_with_error(a, om, *, Or=0.0, ok=None, ol=None, a_start=A_START, steps=STEPS):
    """(f(a), its error), f = d ln D / d ln a = delta_x / delta at a, from the fine run (A18.7, A18.10)."""
    Or, om, ok, ol = densities(om, ol, Or, ok)
    _check_start(a_start, om, Or)
    system = _GrowthSystem(om, ol, Or, ok)
    (d_c, dp_c), (d_f, dp_f) = _two_runs(system, a, a_start, steps)
    f_fine, f_coarse = dp_f / d_f, dp_c / d_c
    err = abs(f_fine - f_coarse) * RICHARDSON
    if err > REL_TOLERANCE * abs(f_fine):  # A18.10
        raise ValueError(f"A18.10: the growth rate's integrator error {err:.2e} exceeds the declared tolerance")
    return f_fine, err


def linder_rate(a, om, *, Or=0.0, gamma=GAMMA_LINDER):
    """Omega_m(a)^gamma, the approximation f ~ Omega_m(a)^0.55 (Linder 2005, to read): a model that stands in for the solution (A18.8)."""
    omega_a = omega_matter_of_a(a, om, Or=Or)
    if not 0.0 < omega_a <= 1.0:  # A18.8: the approximation is a power of a share, so the share must lie in (0, 1]
        raise ValueError(f"A18.8: Omega_m(a) = {omega_a} is outside (0, 1]; the approximation is refused")
    return omega_a**gamma


def growth_rate_model_error(a, om, *, Or=0.0, a_start=A_START, steps=STEPS):
    """|f - Omega_m(a)^0.55|, the residual carried as the approximation's model error (A18.8, labelled: Linder's own
    accuracy is to read, so the computed residual at this point is the size the comparison uses)."""
    f, err = growth_rate_with_error(a, om, Or=Or, a_start=a_start, steps=steps)
    return abs(f - linder_rate(a, om, Or=Or))


def initial_condition_sensitivity(a, om, *, Or=0.0, steps=STEPS):
    """|D(a) from a_start = 1e-3 - D(a) from a_start = 5e-4|: the start's model error, the growing mode's radiation-era
    correction left out (A18.7 and A18.10, labelled). Both starts are in matter domination; the difference is the estimate."""
    d_a = growth_factor(a, om, Or=Or, a_start=A_START, steps=steps)
    d_b = growth_factor(a, om, Or=Or, a_start=0.5 * A_START, steps=steps)
    return abs(d_a - d_b)


def growth_factor_range(a, om, sigma, *, Or=0.0):
    """(low, centre, high) of D(a) over Omega_m +- 3 sigma (the record's box), each end with its integrator error.
    The centre must lie between the ends (A18.8's monotonicity over the box, checked here)."""
    values = []
    for s in (-BOX_SIGMAS, 0.0, BOX_SIGMAS):
        value, err = growth_factor_with_error(a, om + s * sigma, Or=Or)
        values.append((value, err))
    centre = values[1][0]
    lo = min(v - e for v, e in values)
    hi = max(v + e for v, e in values)
    if not values[0][0] <= centre <= values[2][0] and not values[2][0] <= centre <= values[0][0]:
        raise ValueError("A18.8: D(a) is not monotone in Omega_m over the box; the range is refused")
    return lo, centre, hi


def solve_error_against_exact(a_end, *, steps, a_start=A_START):
    """|delta(a_end) - a_end| for Einstein-de Sitter, where the exact growing mode is delta = a, from `steps` RK4 steps
    over the whole range: the integrator's error alone, for the test of its order (A18.10)."""
    system = _GrowthSystem(1.0, 0.0, 0.0, 0.0)
    value, _ = _run(system, a_start, a_end, steps)
    return abs(value - a_end)
