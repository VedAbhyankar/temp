"""The calculator: motion under constant acceleration, in closed form.

    v(t) = v0 + a*t
    x(t) = x0 + v0*t + 0.5*a*t**2

Each answer's range holds the exact value for the inputs given. The calculator is
the reference a stepped particle is checked against, and it moves nothing (A0.18).

Derivation: docs/notes/tier_notes/tier0.md, "Kinematics in closed form: the calculator".
"""

TIER = (0, "")  # the tier that introduced this module

from mathematics.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)
from mathematics.enforcement import decide, enforce


def position_at(x0, v0, a, t):
    """x(t): the position at time t of a start at x0 moving at v0 with acceleration a."""
    _check_start(x0, v0, a)
    require(t, SECOND, "a time t")
    return x0 + v0 * t + 0.5 * a * t * t


def velocity_at(v0, a, t):
    """v(t): the velocity at time t of a start at v0 with acceleration a."""
    require(v0, METRE_PER_SECOND, "a starting velocity v0")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(t, SECOND, "a time t")
    return v0 + a * t


def times_at_position(x0, v0, a, x):
    """Every moment t at which x(t) = x, ascending, negative ones included.

    It is empty when the motion never reaches x, or rests at x for all time.
    """
    _check_start(x0, v0, a)
    require(x, METRE, "a position x")
    return _real_roots(0.5 * a, v0, x0 - x)


def time_at_velocity(v0, a, v):
    """The moment t at which v(t) = v, or None when a is exactly zero and v(t) is constant."""
    require(v0, METRE_PER_SECOND, "a starting velocity v0")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(v, METRE_PER_SECOND, "a velocity v")
    if _exactly_zero(a):
        return None
    enforce("A0.11", decide(a, "!=", Quantity(0.0, a.dimension)),  # A0.11: the divisor a
            f"the acceleration {a!r} may be zero within its error range", IndeterminateError)  # fmt: skip
    return (v - v0) / a


def meeting_times(x1, v1, a1, x2, v2, a2):
    """Every moment t at which x1(t) = x2(t), ascending.

    It is empty when the two never meet, or move as one.
    """
    _check_start(x1, v1, a1)
    _check_start(x2, v2, a2)
    return _real_roots(0.5 * (a1 - a2), v1 - v2, x1 - x2)


def _check_start(x0, v0, a):
    """Refuse a start whose position, velocity or acceleration has the wrong dimension."""
    require(x0, METRE, "a starting position")
    require(v0, METRE_PER_SECOND, "a starting velocity")
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration")


def _exactly_zero(quantity):
    """Whether the quantity is zero with a radius of zero."""
    return quantity.value == 0.0 and quantity.radius == 0.0


def _real_roots(p, q, r):
    """The real roots t of the quadratic, ascending.

        p*t**2 + q*t + r = 0, with p in m/s^2, q in m/s, r in m

    A tangency within the ranges gives one root, its range covering both roots it might be.
    An equation that holds at every t has no root (A0.19).
    One whose leading coefficients may be zero is refused (A0.11).
    """
    if _exactly_zero(p):
        if _exactly_zero(q):
            return []  # A0.19
        enforce("A0.11", decide(q, "!=", Quantity(0.0, q.dimension)),  # A0.11: the divisor q
                f"the velocity {q!r} may be zero within its error range", IndeterminateError)  # fmt: skip
        return [-r / q]
    enforce("A0.11", decide(p, "!=", Quantity(0.0, p.dimension)),  # A0.11: the leading p
            f"the acceleration {2.0 * p!r} may be zero: "
            "line or parabola, the calculator cannot tell", IndeterminateError)  # fmt: skip
    discriminant = q * q - 4.0 * p * r
    if discriminant.upper < 0.0:
        return []
    enforce("A0.11", decide(discriminant, ">=", Quantity(0.0, discriminant.dimension)),  # A0.11
            f"the discriminant {discriminant!r} may be negative: "
            "the body may never reach the position", IndeterminateError)  # fmt: skip
    if discriminant.lower <= 0.0:
        # The discriminant may be zero: any real root lies within sqrt(D) / 2|p| of the vertex.
        vertex = -q / (2.0 * p)
        reach = sqrt(Quantity(discriminant.upper, discriminant.dimension)) / Quantity(
            2.0 * abs(p).lower, p.dimension
        )
        return [vertex.widened_by(reach)]
    root = sqrt(discriminant)
    # k adds two numbers of one sign, so neither root comes from cancellation.
    k = -0.5 * (q + root) if q.value >= 0.0 else -0.5 * (q - root)
    # A0.27: the roots are ordered by nominal value; < would refuse two roots whose ranges overlap (A0.11)
    return sorted([k / p, r / k], key=lambda root: root.value)
