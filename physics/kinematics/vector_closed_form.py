"""The calculator for vectors: motion under constant acceleration, axis by axis.

    x(t) = x0 + v0*t + 0.5*a*t**2
    v(t) = v0 + a*t
Derivation: docs/notes/tier_notes/tier1.md, "Motion in vectors, axis by axis".
Enforces A1.5, A1.13. Proof: tier1.md, "Methods and proofs", `vector_closed_form.py`, the module."""

TIER = (1, "")  # the tier that introduced this module

from physics.kinematics import line_closed_form as calculator_1d
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)
from physics.kinematics.vector_particle import _vector
from mathematics.geometry.vector import Vector2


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


def coupled_position_at(x0, v0, a, k, t):
    """x(t) in a plane where the axes talk (A1.5 bent): a_x = a_x0 - k v_y, so that

        x(t) = x0 + v0 t + a t^2 / 2 - k (v_y0 t^2 / 2 + a_y t^3 / 6)  along the first axis,

    the second axis as in our universe (k = 0 gives position_at)."""
    pull = k * (v0[1] * t * t * 0.5 + a[1] * t * t * t / 6.0)  # A1.5 bent: the first axis loses k * the integral of v_y
    return position_at(x0, v0, a, t) - Vector2(pull, 0.0 * METRE)


def coupled_velocity_at(v0, a, k, t):
    """v(t) in a plane where the axes talk (A1.5 bent): v_x loses k (v_y0 t + a_y t^2 / 2), v_y is ours."""
    pull = k * (v0[1] * t + a[1] * t * t * 0.5)  # A1.5 bent
    return velocity_at(v0, a, t) - Vector2(pull, 0.0 * METRE_PER_SECOND)
