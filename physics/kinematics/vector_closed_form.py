"""The calculator for vectors: motion under constant acceleration, axis by axis.

    x(t) = x0 + v0*t + 0.5*a*t**2
    v(t) = v0 + a*t

Each component is Tier 0's calculator on that axis, bit for bit (A1.5). Relative
motion is subtraction, the Galilean addition of velocities (A1.13).

Derivation: docs/notes/tier_notes/tier1.md, "Motion in vectors, axis by axis".
"""

TIER = (1, "")  # the tier that introduced this module

from physics.kinematics import line_closed_form as calculator_1d
from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, require
from physics.kinematics.vector_particle import _vector


def position_at(x0, v0, a, t):
    """x(t), a vector, for a start at x0 moving at v0 with acceleration a."""
    _check_start(x0, v0, a)
    require(t, SECOND, "a time t")
    return x0 + v0 * t + 0.5 * a * t * t


def velocity_at(v0, a, t):
    """v(t): the velocity at time t of a start at v0 with acceleration a."""
    _vector(v0, METRE_PER_SECOND, "a starting velocity v0")
    _vector(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(t, SECOND, "a time t")
    return v0 + a * t


def times_at(x0, v0, a, axis, value):
    """Every moment at which the position's component on `axis` equals `value`, ascending.

    It is Tier 0's question, asked of one axis.
    """
    _check_start(x0, v0, a)
    return calculator_1d.times_at_position(x0[axis], v0[axis], a[axis], value)


def relative_velocity(of, seen_from):
    """The velocity of `of` as seen from a body moving at `seen_from` (A1.13)."""
    _vector(of, METRE_PER_SECOND, "a velocity")
    _vector(seen_from, METRE_PER_SECOND, "a velocity")
    return of - seen_from


def relative_position(of, seen_from):
    """Where `of` is, seen from a body at `seen_from`."""
    _vector(of, METRE, "a position")
    _vector(seen_from, METRE, "a position")
    return of - seen_from


def _check_start(x0, v0, a):
    """Refuse a start whose vectors have the wrong dimensions or numbers of axes."""
    _vector(x0, METRE, "a starting position x0")
    _vector(v0, METRE_PER_SECOND, "a starting velocity v0")
    _vector(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    if not x0.axes == v0.axes == a.axes:
        raise ValueError("x0, v0 and a must have one number of axes")
