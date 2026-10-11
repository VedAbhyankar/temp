"""The calculator for vectors: motion under constant acceleration, axis by
axis, in closed form.

x(t) = x0 + v0*t + 0.5*a*t**2 and v(t) = v0 + a*t hold for vectors because
they hold for each component separately (A1.5): the same arithmetic as Tier 0's
calculator, in the same order, so each component is bit for bit what Tier 0
gives. When a component reaches a value is Tier 0's own question, answered by
Tier 0's closed form. Like Tier 0's, this calculator never moves anything.

Relative motion is subtraction: the velocity of one body seen from another is
the difference of their velocities, with no limit on it (A1.13, the Galilean
addition of velocities; Tier 13b replaces it).
"""

from engine.tier0_kinematics_scalar import closed_form as calculator_1d
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)
from engine.tier1_vectors.particle import _vector


def position_at(x0, v0, a, t):
    """x(t), a vector, for a start at x0 moving at v0 with acceleration a."""
    _check_start(x0, v0, a)
    require(t, SECOND, "a time t")
    return x0 + v0 * t + 0.5 * a * t * t


def velocity_at(v0, a, t):
    """v(t), a vector."""
    _vector(v0, METRE_PER_SECOND, "a starting velocity v0")
    _vector(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    require(t, SECOND, "a time t")
    return v0 + a * t


def times_at(x0, v0, a, axis, value):
    """Every moment (ascending) at which the position's component on `axis`
    equals `value`: Tier 0's question about one axis."""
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
    _vector(x0, METRE, "a starting position x0")
    _vector(v0, METRE_PER_SECOND, "a starting velocity v0")
    _vector(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
    if not x0.axes == v0.axes == a.axes:
        raise ValueError("x0, v0 and a must have one number of axes")
