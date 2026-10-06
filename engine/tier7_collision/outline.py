"""Where a body's shape lies in the plane now: its outline (A7.1).

Tier 6's shapes give a body its moment of inertia; Tier 7 needs where the shape
is. A disc's outline is its centre and its radius. A box's outline is a convex
polygon: its four corners, counterclockwise, and the outward unit normal of each
face, every one turned by the body's angle. The body's own x axis points along
the unit vector u = (cos theta, sin theta) and its own y axis along u turned a
quarter turn, u_perp = (-sin theta, cos theta); a corner of a box w by h lies at
x + (+-w/2) u + (+-h/2) u_perp, and its faces' normals are u, u_perp, -u and
-u_perp. Each is worked in the engine's arithmetic, so a corner's range holds
the true corner of every place and angle the body's ranges allow.

A rod (a box of no height) and a dumbbell (two lumps on a massless rod) have no
inside for another shape to enter, and have no outline (A7.1).

An outline's bounding box is the smallest box with sides along the scene's axes
that holds it: a disc's is its centre -+ (r, r); a polygon's runs from its
corners' least to their greatest coordinate on each axis.
"""

from engine.tier0_kinematics_scalar.quantity import _make, _up
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector, Vector2
from engine.tier6_rotation.body import perpendicular, reduced
from engine.tier6_rotation.shapes import Box, Disc


class Round:
    """A disc's outline: its centre, a place, and its radius, a length."""

    __slots__ = ("centre", "radius")
    kind = "disc"

    def __init__(self, centre, radius):
        self.centre, self.radius = centre, radius

    def __repr__(self):
        return f"Round(centre={self.centre}, radius={self.radius})"


class Polygon:
    """A convex polygon: its centre (the body's centre of mass), its corners
    counterclockwise, and for each face i, from corner i to corner i + 1, its
    outward unit normal."""

    __slots__ = ("centre", "corners", "normals")
    kind = "polygon"

    def __init__(self, centre, corners, normals):
        self.centre, self.corners, self.normals = centre, list(corners), list(normals)

    def face(self, i):
        """Face i's two ends, corner i and corner i + 1, and its outward normal."""
        k = len(self.corners)
        return self.corners[i % k], self.corners[(i + 1) % k], self.normals[i % k]

    def __repr__(self):
        return f"Polygon(corners={self.corners})"


def has_outline(shape):
    """Whether a shape has an inside another can enter: a disc, or a box whose
    height is surely more than zero (A7.1)."""
    return isinstance(shape, Disc) or (isinstance(shape, Box) and shape.height.lower > 0.0)


def outline(shape, x, theta):
    """The outline of a body of `shape` with its centre at x, turned by theta
    (A7.1): a Round for a disc, a Polygon for a box. A rod or a dumbbell is refused."""
    if isinstance(shape, Disc):
        return Round(x, shape.radius)
    if not has_outline(shape):  # A7.1
        raise ValueError(
            f"{shape!r} has no inside for another shape to enter: contact needs a disc or a box "
            "with a height (A7.1)"
        )
    angle = reduced(theta)
    along = Vector2(angles.cos(angle), angles.sin(angle))  # the body's own x, a unit vector
    up = perpendicular(along)  # its own y
    half_w, half_h = shape.width * 0.5, shape.height * 0.5
    right, top = along * half_w, up * half_h
    corners = [x + right - top, x + right + top, x - right + top, x - right - top]
    return Polygon(x, corners, [along, up, -along, -up])


def least(values):
    """A quantity holding the least of several: from the least of their lower
    ends to the least of their upper ends."""
    values = list(values)
    return _span(min(v.lower for v in values), min(v.upper for v in values), values[0])


def greatest(values):
    """A quantity holding the greatest of several."""
    values = list(values)
    return _span(max(v.lower for v in values), max(v.upper for v in values), values[0])


def _span(low, high, like):
    middle = 0.5 * low + 0.5 * high
    return _make(middle, like.dimension, _up(max(high - middle, middle - low)))


def bounds(shape_outline):
    """The bounding box of an outline, (low, high): two places whose components
    hold the outline's least and greatest coordinate on each axis (A7.2)."""
    if isinstance(shape_outline, Round):
        r = shape_outline.radius
        reach = Vector2(r, r)
        return shape_outline.centre - reach, shape_outline.centre + reach
    corners = shape_outline.corners
    axes = range(corners[0].axes)
    low = Vector(*(least(c[i] for c in corners) for i in axes))
    high = Vector(*(greatest(c[i] for c in corners) for i in axes))
    return low, high
