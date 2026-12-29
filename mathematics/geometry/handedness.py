"""Handedness: whether a frame of three axes is right-handed, and the reflection of a vector.

A frame e1, e2, e3 is right-handed when its triple product e1 · (e2 × e3) is positive, +1,
and left-handed when it is negative, -1 (A1.27). The cross product is the right-handed one
of Vector.cross; in a left-handed frame, a × b is -(a × b) as Vector.cross gives it, so every
cross product changes sign and the triple product of the standard axes is -1.

reflect(v, n) is v - 2 (v · n) n, the mirror image of v in the plane through the origin with
unit normal n. A reflection has determinant -1, so it turns a right-handed frame into a
left-handed one, and it reverses every cross product it carries along: the mirror image of
a helix is left-handed where the helix is right-handed.

Derivation: docs/notes/tier_notes/tier1.md, "Handedness" (re-opening 12).
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, agrees
from mathematics.geometry.vector import AxisCountError, Vector

RIGHT = 1  # the handedness of a frame whose triple product is positive (A1.27)
LEFT = -1  # a frame whose triple product is negative (A1.27)
ONE = Quantity(1.0, DIMENSIONLESS)


def product(handed, a, b):
    """a × b in a frame of handedness `handed`, RIGHT or LEFT (A1.27).

    The right-handed product is Vector.cross; in a left-handed frame it is its negative.
    """
    if handed not in (RIGHT, LEFT):
        raise ValueError(f"a frame is right-handed (+1) or left-handed (-1), not {handed!r}")
    found = a.cross(b)
    if handed == RIGHT:
        return found
    return -found  # A1.27: a left-handed frame reverses every cross product


def triple_product(e1, e2, e3, handed=RIGHT):
    """e1 · (e2 × e3) in a frame of handedness `handed`, a quantity: its sign is the frame's
    handedness, and its size the volume of the parallelepiped the three vectors span (A1.27).

        e1 · (e2 × e3) = Σ e1_i (e2 × e3)_i
    """
    for v in (e1, e2, e3):
        if not isinstance(v, Vector) or v.axes != 3:  # A1.27: a frame has three axes
            raise AxisCountError(f"a frame's handedness needs vectors of three axes, not {v!r}")
    return e1.dot(product(handed, e2, e3))


def handedness(e1, e2, e3, handed=RIGHT):
    """The handedness of the frame e1, e2, e3: RIGHT (+1) or LEFT (-1), the sign of its triple
    product (A1.27). Refused where the triple product's range holds zero, the frame's vectors
    lying in one plane, since no sign is then proven.
    """
    triple = triple_product(e1, e2, e3, handed)
    if triple.lower > 0.0:
        return RIGHT
    if triple.upper < 0.0:
        return LEFT
    raise ValueError(f"the frame's triple product {triple} may be zero: its handedness is not "
                     "proven (A1.27)")


def reflect(v, normal):
    """The mirror image of v in the plane through the origin whose unit normal is `normal`.

        v' = v - 2 (v · n) n

    Its length is kept, and reflecting twice gives v back. The normal must be a unit vector,
    its length's range holding one (A1.27).
    """
    if not isinstance(v, Vector) or not isinstance(normal, Vector) or normal.axes != v.axes:
        raise AxisCountError("a reflection needs a vector and a normal of one number of axes")
    if not agrees(normal.magnitude(), ONE):  # A1.27: a plane's normal is a unit vector
        raise ValueError(f"a plane's normal is a unit vector, and {normal} is not (A1.27)")
    return v - (2.0 * v.dot(normal)) * normal
