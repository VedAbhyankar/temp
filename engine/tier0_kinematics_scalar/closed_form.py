"""The calculator: motion under constant acceleration, in closed form.

v = dx/dt and a = dv/dt, with a constant, integrate from t = 0 to

    v(t) = v0 + a*t
    x(t) = x0 + v0*t + 0.5*a*t**2

These are exact. They are the reference a stepped simulation is checked
against; they never move anything themselves, and Tier 0 steps every particle
by forward Euler alone (particle.py).
"""

import math


def position_at(x0, v0, a, t):
    """x(t) in m, for a start at x0 (m) moving at v0 (m/s) with acceleration a (m/s^2), t in s."""
    return x0 + v0 * t + 0.5 * a * t * t


def velocity_at(v0, a, t):
    """v(t) in m/s."""
    return v0 + a * t


def times_at_position(x0, v0, a, x):
    """Every moment t (s, ascending, negative ones included) at which x(t) = x.

    Empty when the motion never reaches x, and when it rests at x for all time,
    since then no moment is the moment of arrival.
    """
    return _real_roots(0.5 * a, v0, x0 - x)


def time_at_velocity(v0, a, v):
    """The moment t (s) at which v(t) = v; None when a = 0, since the velocity
    then never changes."""
    if a == 0:
        return None
    return (v - v0) / a


def meeting_times(x1, v1, a1, x2, v2, a2):
    """Every moment t (s, ascending) at which two motions are at the same place:
    x1(t) = x2(t). Empty when they never meet, and when they move as one."""
    return _real_roots(0.5 * (a1 - a2), v1 - v2, x1 - x2)


def _real_roots(p, q, r):
    """The real t with p*t**2 + q*t + r = 0, ascending; a double root once."""
    if p == 0:
        return [] if q == 0 else [-r / q]
    discriminant = q * q - 4 * p * r
    if discriminant < 0:
        return []
    if discriminant == 0:
        return [-q / (2 * p)]
    # k is a sum of two numbers of one sign, so neither root is found by
    # subtracting nearly equal numbers.
    k = -0.5 * (q + math.copysign(math.sqrt(discriminant), q))
    return sorted([k / p, r / k])
