"""The calculator: motion under constant acceleration, in closed form.

v = dx/dt and a = dv/dt, with a constant, integrate from t = 0 to

    v(t) = v0 + a*t
    x(t) = x0 + v0*t + 0.5*a*t**2

These are exact. Evaluated in Quantity arithmetic, each answer's range holds
the exact value for the inputs given, every rounding counted. They are the
reference a stepped simulation is checked against; they never move anything
themselves, and Tier 0 steps every particle by forward Euler alone
(particle.py) (A0.18).
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)


def position_at(x0, v0, a, t):
    """x(t): the position at time t of a start at x0 moving at v0 with acceleration a."""
    _check_start(x0, v0, a)
    require(t, SECOND, "a time t")
    return x0 + v0 * t + 0.5 * a * t * t


def velocity_at(v0, a, t):
    """v(t)."""
    require(v0, METRE_PER_SECOND, "a starting velocity v0")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(t, SECOND, "a time t")
    return v0 + a * t


def times_at_position(x0, v0, a, x):
    """Every moment t (ascending, negative ones included) at which x(t) = x.

    Empty when the motion never reaches x, and when it rests at x for all
    time, since then no moment is the moment of arrival.
    """
    _check_start(x0, v0, a)
    require(x, METRE, "a position x")
    return _real_roots(0.5 * a, v0, x0 - x)


def time_at_velocity(v0, a, v):
    """The moment t at which v(t) = v; None when a is exactly zero, since the
    velocity then never changes."""
    require(v0, METRE_PER_SECOND, "a starting velocity v0")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(v, METRE_PER_SECOND, "a velocity v")
    if _exactly_zero(a):
        return None
    if a.lower <= 0.0 <= a.upper:  # A0.11
        raise IndeterminateError(f"the acceleration {a!r} may be zero within its error range")
    return (v - v0) / a


def meeting_times(x1, v1, a1, x2, v2, a2):
    """Every moment t (ascending) at which two motions are at the same place:
    x1(t) = x2(t). Empty when they never meet, and when they move as one."""
    _check_start(x1, v1, a1)
    _check_start(x2, v2, a2)
    return _real_roots(0.5 * (a1 - a2), v1 - v2, x1 - x2)


def _check_start(x0, v0, a):
    require(x0, METRE, "a starting position")
    require(v0, METRE_PER_SECOND, "a starting velocity")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration")


def _exactly_zero(quantity):
    return quantity.value == 0.0 and quantity.radius == 0.0


def _real_roots(p, q, r):
    """The real t with p*t**2 + q*t + r = 0 (p in m/s^2, q in m/s, r in m),
    ascending; a tangency within the error ranges as one root whose range
    covers both roots it might be. An equation that holds at every t, a body
    resting where it is asked to arrive, has no root (A0.19); one whose
    leading coefficients may be zero is refused (A0.11)."""
    if _exactly_zero(p):
        if _exactly_zero(q):
            return []  # A0.19
        if q.lower <= 0.0 <= q.upper:  # A0.11
            raise IndeterminateError(f"the velocity {q!r} may be zero within its error range")
        return [-r / q]
    if p.lower <= 0.0 <= p.upper:  # A0.11
        raise IndeterminateError(
            f"the acceleration {2.0 * p!r} may be zero: "
            "line or parabola, the calculator cannot tell"
        )
    discriminant = q * q - 4.0 * p * r
    if discriminant.upper < 0.0:
        return []
    if discriminant.lower <= 0.0:
        # Within its range the discriminant may be zero: the roots, if real, lie within
        # sqrt(discriminant) / (2|p|) of the vertex.
        vertex = -q / (2.0 * p)
        reach = sqrt(Quantity(discriminant.upper, discriminant.dimension)) / Quantity(
            2.0 * abs(p).lower, p.dimension
        )
        return [vertex.widened_by(reach)]
    root = sqrt(discriminant)
    # k adds two numbers of one sign, so neither root comes from cancellation.
    k = -0.5 * (q + root) if q.value >= 0.0 else -0.5 * (q - root)
    return sorted([k / p, r / k])
