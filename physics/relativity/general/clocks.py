"""A clock's rate in the weak field: at rest, the first-order redshift, and the proper time along a path.

A clock at rest at a place counts dτ = √(-g_tt) dt = √(1 + 2Φ/c^2) dt (A15a.1). To the first order,
dτ/dt = 1 + Φ/c^2, and the first-order remainder is bounded below (A15a.3). A clock on a path counts
dτ = √(-ds^2)/c along the path, integrated by Simpson's rule; its truncation is proven from a bound on
the integrand's second derivative when the caller gives one, and otherwise estimated from the step
halved (A15a.4).

Derivation: docs/notes/tier_notes/tier15a.md, "Clocks in the weak field".
"""

TIER = (15, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import SECOND, UNIT_ROUNDOFF, Dimension, between, require, sqrt
from mathematics.geometry.spacetime import C
from physics.relativity.general.metric import (
    POTENTIAL,
    metric_components,
    newtonian_potential,
    weak_field_ratio,
)

VELOCITY_SQUARED = Dimension(length=2, time=-2)  # m^2/s^2: a speed squared (A15a.5)

PANELS = 256  # the Simpson panels of a path's integral by default, an even count (A15a.4)
CURVATURE = Dimension(time=-2)  # the second derivative of dτ/dt with respect to t, 1/s^2 (A15a.4)
# A bound computed in floats is raised by this relative margin and one step up: each bound below takes at most
# eight roundings to nearest, each at most u relatively, and two powers ** whose error the C library keeps under a
# few units in the last place (not an IEEE guarantee); 32 u holds them all with room (audit D1).
BOUND_MARGIN = 32.0 * UNIT_ROUNDOFF


def _up(bound):
    """A bound computed in floats, moved outward past its own roundings (BOUND_MARGIN)."""
    return math.nextafter(bound * (1.0 + BOUND_MARGIN), math.inf)


def rate_at_rest(phi, c=C):
    """dτ/dt of a clock at rest where the potential is Φ: √(1 + 2Φ/c^2) (A15a.1)."""
    g_tt, _ = metric_components(phi, c)
    return sqrt(-g_tt)


def _first_order_error(u_max):
    """The bound on |√(1 + 2u) - (1 + u)| for |u| <= u_max, from Taylor's remainder (A15a.3):

        |R| <= (u^2 / 2) (1 - 2|u|)^(-3/2)

    The second derivative of √(1 + 2u) is -(1 + 2u)^(-3/2), and the remainder takes its value
    at some point between 0 and u."""
    return _up((u_max * u_max / 2.0) * (1.0 - 2.0 * u_max) ** -1.5)


def _ratio(phi, c=C):
    """The largest magnitude that Φ/c^2 reaches over the potential's range, a plain number."""
    u = phi / (c * c)
    return max(abs(u.lower), abs(u.upper))


def rate_truncation(phi, c=C):
    """At most what the first-order rate 1 + Φ/c^2 leaves out of √(1 + 2Φ/c^2), a plain number (A15a.3).

    For the Earth's surface, Φ/c^2 = -6.96 × 10^-10 and the bound is 2.4 × 10^-19."""
    u_max = _ratio(require(phi, POTENTIAL, "a potential Φ"), c)
    if u_max >= 0.5:  # A15a.1: the weak field
        raise ValueError("the first-order bound holds for |Φ|/c^2 below 1/2 (A15a.1)")
    return _first_order_error(u_max)


def clock_rate_shift(phi_1, phi_2, c=C):
    """The fractional rate difference of two clocks at rest, to the first order: (Φ_2 - Φ_1)/c^2 (A15a.3).

    The clock at place 2 counts this much more time per unit of time than the clock at place 1.
    A shift of 2.46 × 10^-15 is kept as a shift: 1 + shift would round it to binary64's digits."""
    u_1 = phi_1 / (c * c)
    u_2 = phi_2 / (c * c)
    return u_2 - u_1


def clock_rate_ratio(phi_1, phi_2, c=C):
    """dτ_2/dτ_1 for two clocks at rest, to the first order: 1 + (Φ_2 - Φ_1)/c^2 (A15a.3).

    A signal sent from place 1 and received at place 2 arrives at the reciprocal of this ratio."""
    return 1.0 + clock_rate_shift(phi_1, phi_2, c)


def clock_rate_ratio_bound(phi_1, phi_2, c=C):
    """At most what the first-order ratio leaves out of the exact ratio, a plain number (A15a.3).

    With m the larger of |Φ_1|/c^2 and |Φ_2|/c^2, the remainder obeys

        |ratio - (1 + Δu)| <= (m^2 (1 + m) k + 2 m^2) / √(1 - 2m),   k = (1 - 2m)^(-3/2),

    the two rates' remainders, the product of the first clock's rate and the difference Δu."""
    m = max(_ratio(phi_1, c), _ratio(phi_2, c))
    if m >= 0.5:  # A15a.1
        raise ValueError("the first-order bound holds for |Φ|/c^2 below 1/2 (A15a.1)")
    k = (1.0 - 2.0 * m) ** -1.5
    return _up((m * m * (1.0 + m) * k + 2.0 * m * m) / (1.0 - 2.0 * m) ** 0.5)


def proper_time_at_rest(phi, interval, c=C):
    """The time a clock at rest where the potential is Φ counts in `interval` of the scene's time."""
    require(interval, SECOND, "a coordinate time interval")
    return rate_at_rest(phi, c) * interval


def _simpson(values, step):
    """Simpson's rule over values[0..n] with n even: step/3 (f0 + 4 f1 + 2 f2 + ... + fn)."""
    total = values[0] + values[-1]
    for i in range(1, len(values) - 1):
        total = total + (4.0 if i % 2 else 2.0) * values[i]
    return total * (step / 3.0)


def proper_time_along(gm, motion, t0, t1, panels=PANELS, c=C, curvature=None):
    """The proper time a clock on a path counts from t0 to t1, in seconds (A15a.4).

        τ = ∫ √(-ds^2)/c dt,   -ds^2/c^2 = (1 + 2u) - (1 - 2u) |v|^2/c^2,   u = Φ/c^2

    gm: G M of the fixed source (A15a.2). motion(t): the clock's place (a Vector2, metres) and
    velocity (a Vector2, m/s) at time t. curvature: a bound M on |d^2(dτ/dt)/dt^2| over [t0, t1],
    in 1/s^2, when the caller can prove one.

    With M, the range is proven. On the doubled step H = 2h, Simpson's sum is (2 M_H + T_H)/3 of
    the midpoint and trapezoid sums, whose errors are at most (t1 - t0) H^2 M/24 and
    (t1 - t0) H^2 M/12; so |τ - S| <= (2/9)(t1 - t0) h^2 M. Without M, the sum on half as many
    panels gives Richardson's estimate (fine - coarse)/15, an estimate and not a bound, and the
    range is the extrapolated sum with that estimate either side.
    """
    require(t0, SECOND, "a start time")
    require(t1, SECOND, "an end time")
    if panels < 2 or panels % 2:
        raise ValueError(f"Simpson's rule needs an even count of panels, not {panels} (A15a.4)")
    step = (t1 - t0) / float(panels)
    values = [_rate_on_path(gm, motion, t0 + float(i) * step, c) for i in range(panels + 1)]
    fine = _simpson(values, step)
    if curvature is not None:  # A15a.4: the proven bound from the integrand's second derivative
        require(curvature, CURVATURE, "a bound on the integrand's second derivative")
        if curvature.lower < 0.0:
            raise ValueError("a bound on a magnitude is not below zero (A15a.4)")
        error = (2.0 / 9.0) * (t1 - t0) * step * step * curvature
        return between(fine - error, fine + error)
    coarse = _simpson(values[::2], 2.0 * step)
    estimate = (fine - coarse) * (1.0 / 15.0)  # A15a.4: Richardson's estimate, which proves no bound
    improved = fine + estimate
    error = _absolute(estimate)
    return between(improved - error, improved + error)


def _rate_on_path(gm, motion, t, c):
    """dτ/dt of the clock at t, from its place and velocity (A15a.1, A15a.4)."""
    place, velocity = motion(t)
    phi = newtonian_potential(gm, place.magnitude())  # A15a.2: the fixed source at the origin
    g_tt, g_xx = metric_components(phi, c)
    beta_squared = velocity.dot(velocity) / (c * c)
    return sqrt(-g_tt - g_xx * beta_squared)


def _absolute(q):
    """The magnitude of a quantity, a plain value with the same dimension."""
    return q if q.value >= 0.0 else -q


def rate_excess(phi, speed_squared, c=C):
    """sqrt(-g_tt - g_xx β^2) - sqrt(1 - β^2), a plain number: a clock's rate beyond Tier 13b's 1/γ (A15a.1, A15a.5).

    With u = Φ/c^2 and β^2 = |v|^2/c^2, the rate of 15a is √(1 - β² + 2u(1 + β²)), so the excess is

        2u(1 + β²) / (√(1 - β² + 2u(1 + β²)) + √(1 - β²)),

    the same number without subtracting two nearly equal roots: a clock at rest on the Earth's surface has
    u = -6.96 × 10^-10, and its excess is u itself to the first order. The first-order remainder of the rate is
    rate_truncation's bound, carried by the Scene as a model error (A15a.3, A15a.5)."""
    u = weak_field_ratio(require(phi, POTENTIAL, "a potential Φ"), c).value
    beta_squared = (require(speed_squared, VELOCITY_SQUARED, "a speed squared") / (c * c)).value
    if beta_squared >= 1.0:  # A13.4: a clock's speed is below c
        raise ValueError(f"a clock's speed is below c, not β^2 = {beta_squared} (A13.4)")
    flat = math.sqrt(1.0 - beta_squared)
    lift = 2.0 * u * (1.0 + beta_squared)
    return lift / (math.sqrt(flat * flat + lift) + flat)


def excess_curvature(gm, r, v2, a2, c=C):
    """A bound M on |d²(excess)/dt²| along a body's path, a plain number per second squared (A15a.5).

    gm (m³/s²), r (m), v2 = |v|² (m²/s²), a2 = |a|² (m²/s⁴), all plain numbers, for a body under the planet's pull
    and its given acceleration a, and the excess as rate_excess gives it, a function E(u, β²) of u = Φ/c² and β².
    Along the path, with |∇Φ| = G M / r² and |∇∇Φ| ≤ 2 G M / r³:

        |u'| ≤ u1 = G M |v| / (r² c²),                 |u''| ≤ u2 = (|a| G M / r² + 2 |v|² G M / r³) / c²
        |u| ≤ ub = G M / (r c²),                        |β²'| ≤ b1 = 2 |v| |a| / c²
        |β²''| ≤ b2 = 2 (3 G M |v|² / r³ + |a|²) / c²  (using |ȧ| ≤ 3 G M |v| / r³ for the pull)

    The chain rule gives f'' = E_u u'' + E_β β'' + E_uu u'² + 2E_uβ u'β' + E_ββ β'², with b = β². On the domain
    |u| ≤ 10⁻² and b ≤ 10⁻¹, enforced below, R = 1 − b + 2u(1 + b) ≥ 0.878, and from E_u = (1 + b) R^(−1/2):
    |E_u| ≤ 1.1/0.937 ≤ 2, |E_uu| = (1 + b)² R^(−3/2) ≤ 1.47 ≤ 2, and
    |E_uβ| = |R^(−1/2) − (1 + b)(2u − 1) R^(−3/2)/2| ≤ 1.067 + 0.682 ≤ 2. E_β and E_ββ vanish at u = 0 (the excess is
    zero there for every b), so by the mean value theorem |E_β| ≤ |u| max|E_uβ| ≤ 2|u| and |E_ββ| ≤ |u| max|E_uββ|,
    with E_uββ = −(2u − 1) R^(−3/2) + (3/4)(1 + b)(2u − 1)² R^(−5/2), of size at most 1.24 + 1.19 ≤ 3. So
    |f''| ≤ 2 u2 + 2 ub b2 + 2 u1² + 4 u1 b1 + 3 ub b1². The bound holds for a body moved by the planet's pull and its
    given acceleration alone, and on the domain above (A15a.5)."""
    c2 = c * c
    speed, accel = math.sqrt(v2), math.sqrt(a2)
    u1 = gm * speed / (r * r * c2)
    u2 = (accel * gm / (r * r) + 2.0 * v2 * gm / (r * r * r)) / c2
    ub = gm / (r * c2)
    b1 = 2.0 * speed * accel / c2
    b2 = 2.0 * (3.0 * gm * v2 / (r * r * r) + a2) / c2
    if not (ub <= 1e-2 and v2 / c2 <= 1e-1):  # A15a.5: the partials' bounds hold on |u| <= 1e-2, beta^2 <= 1e-1
        raise ValueError(f"the excess's curvature bound holds for |u| <= 1e-2 and beta^2 <= 0.1, not {ub!r} and "
                         f"{v2 / c2!r} (A15a.5)")
    return 2.0 * u2 + 2.0 * ub * b2 + 2.0 * u1 * u1 + 4.0 * u1 * b1 + 3.0 * ub * b1 * b1


def trapezoid_error(step, curvature):
    """At most the trapezoid rule's error over one step of length h: h^3/12 times the bound M on |f''| (A15a.5).

    The composite error of N such steps is at most N h^3 M/12 = (T h^2/12) M, the textbook bound (Burden and
    Faires, section 4.1); the Scene sums it over its steps as the declared error of the proper time."""
    return step * step * step * curvature / 12.0
