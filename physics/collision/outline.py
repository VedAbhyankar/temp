"""Where a body's shape lies in the plane now: its outline (A7.1).

A disc's outline is its centre and radius; a box's is a convex polygon, its corners and
face normals turned by the body's angle. A rod and a dumbbell have none. Derivation:
docs/notes/tier_notes/tier7.md, "Which pairs to test".
"""

TIER = (7, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity, between
from mathematics.special import angles
from mathematics.geometry.vector import Vector, Vector2
from physics.rotation.body import perpendicular, reduced
from physics.rotation.shapes import Box, Disc


class Round:
    """A disc's outline: its centre, a place, and its radius, a length."""

    __slots__ = ("centre", "radius")
    kind = "disc"

    def __init__(self, centre, radius):
        """A disc of this centre and radius."""
        self.centre, self.radius = centre, radius

    def __repr__(self):
        """The centre and the radius."""
        return f"Round(centre={self.centre}, radius={self.radius})"


class Polygon:
    """A convex polygon: its centre, its corners counterclockwise, and each face's
    outward unit normal, face i running from corner i to corner i + 1."""

    __slots__ = ("centre", "corners", "normals")
    kind = "polygon"

    def __init__(self, centre, corners, normals):
        """A polygon of these corners, counterclockwise, and the outward normal of each face."""
        self.centre, self.corners, self.normals = centre, list(corners), list(normals)

    def face(self, i):
        """Face i's two ends, corner i and corner i + 1, and its outward normal."""
        k = len(self.corners)
        return self.corners[i % k], self.corners[(i + 1) % k], self.normals[i % k]

    def __repr__(self):
        """The corners."""
        return f"Polygon(corners={self.corners})"


def has_outline(shape):
    """Whether a shape has an inside: a disc, or a box of surely positive height (A7.1)."""
    return isinstance(shape, Disc) or (isinstance(shape, Box) and shape.height.lower > 0.0)


def outline(shape, x, theta):
    """A Round for a disc, a Polygon for a box, centred at x and turned by theta (A7.1).

    A rod or a dumbbell is refused.
    """
    if isinstance(shape, Disc):
        return Round(x, shape.radius)
    if not has_outline(shape):  # A7.1
        raise ValueError(
            f"{shape!r} has no inside for another shape to enter: contact needs a disc or a box "
            "with a height (A7.1)"
        )
    angle = reduced(theta)  # the angle less its whole turns, so the series in it stay short
    along = Vector2(angles.cos(angle), angles.sin(angle))  # the body's own x, a unit vector
    up = perpendicular(along)  # its own y
    right, top = shape.width * 0.5 * along, shape.height * 0.5 * up
    corners = [x + right - top, x + right + top, x - right + top, x - right - top]
    return Polygon(x, corners, [along, up, -along, -up])


def of(body):
    """The outline of a rigid or static body where it is now, turned to its angle (A7.1)."""
    return outline(body.shape, body.x, body.orientation)


def least(values):
    """The least of several quantities: from the least lower end to the least upper end."""
    values = list(values)
    dimension = values[0].dimension
    low, high = min(v.lower for v in values), min(v.upper for v in values)
    return between(Quantity(low, dimension), Quantity(high, dimension))


def greatest(values):
    """The greatest of several quantities: from the greatest lower end to the greatest upper."""
    values = list(values)
    dimension = values[0].dimension
    low, high = max(v.lower for v in values), max(v.upper for v in values)
    return between(Quantity(low, dimension), Quantity(high, dimension))


def bounds(shape_outline):
    """The outline's bounding box, (low, high), its sides along the scene's axes (A7.2)."""
    if isinstance(shape_outline, Round):
        r = shape_outline.radius
        reach = Vector2(r, r)
        return shape_outline.centre - reach, shape_outline.centre + reach
    corners = shape_outline.corners
    axes = range(corners[0].axes)
    low = Vector(*(least(c[i] for c in corners) for i in axes))
    high = Vector(*(greatest(c[i] for c in corners) for i in axes))
    return low, high
