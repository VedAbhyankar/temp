"""A frame that moves without turning: what a body's motion reads in it, and the force it adds.

The frame's origin is at X, moving at V with acceleration A; its axes stay parallel to
the scene's. A body at x reads x' = x - X there. Differentiating twice gives
a' = a - A, so the second law in the frame needs one force more, the frame force
-m A (A2.20). The scene itself steps in an inertial frame (A2.10).

Derivation: docs/notes/tier_notes/tier2.md, "A frame that accelerates".
"""

TIER = (2, "")  # the tier that introduced this module

from mathematics.core.enforcement import enforce
from mathematics.core.quantity import METRE_PER_SECOND_SQUARED, DimensionError
from mathematics.geometry.vector import Vector
from physics.dynamics import closed_form


def seen(quantity, of_origin):
    """A place, velocity or acceleration as the frame reads it (A2.20).

    x' = x - X,  v' = v - V,  a' = a - A
    """
    q = _vector(quantity)
    o = _vector(of_origin)
    enforce("A2.20", q.dimension == o.dimension,  # a quantity and the frame's in one dimension (A0.5)
            f"a frame's vectors must have the same dimension, not {q.dimension} and {o.dimension}",
            DimensionError)  # fmt: skip
    return q - o


def frame_force(mass, origin_acceleration, signs=closed_form.POSITIVE):
    """The force the frame adds to every body with a mass, its origin accelerating (A2.20).

    F_frame = -m A
    """
    m = closed_form.checked_mass(mass, signs)  # A2.2, as the universe has it
    return -m * closed_form.checked_vector(origin_acceleration, METRE_PER_SECOND_SQUARED,
                                           "the frame's acceleration (A2.20)")


def unexplained(seen_acceleration, counted_force, mass):
    """The acceleration seen in the frame that the forces counted there leave over (A2.20).

    a' - F_counted (1/m): zero on every axis where the first two laws hold. Only the scene's
    own frame is inertial (A2.10): read in any other, the leftover is zero only once every
    term of that frame is counted.
    """
    return _vector(seen_acceleration) - closed_form.acceleration(counted_force, mass)  # A2.10


def holds(leftover):
    """Whether an unexplained acceleration holds zero within its ranges, on every axis (A2.20)."""
    return all(part.lower <= 0.0 <= part.upper for part in _vector(leftover))


def _vector(value):
    enforce("A1.1", isinstance(value, Vector),  # a type
            f"a frame reads vectors, not {value!r}", TypeError)  # fmt: skip
    return value
