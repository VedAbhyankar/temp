"""The page's plane: a point of the drawing as a vector, a box, and the frame from data to page.

Page coordinates run right and down, in SVG pixels. A Frame turns a point of the scene (metres,
up positive) into a page point. All of it is drawing geometry; none of it is physics.
"""

import math


class P:
    """A point or a displacement on the page, with the vector operations a drawing needs."""

    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)

    def __add__(self, other):
        return P(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return P(self.x - other.x, self.y - other.y)

    def __mul__(self, k):
        return P(k * self.x, k * self.y)

    __rmul__ = __mul__

    def __neg__(self):
        return P(-self.x, -self.y)

    def dot(self, other):
        return self.x * other.x + self.y * other.y

    def norm(self):
        return math.hypot(self.x, self.y)

    def unit(self):
        n = self.norm()
        return P(1.0, 0.0) if n == 0.0 else (1.0 / n) * self

    def normal(self):
        """The displacement turned a quarter turn anticlockwise on the screen (right to up)."""
        return P(self.y, -self.x)

    def angle(self):
        """The direction on the page, radians anticlockwise from the right, y up."""
        return math.atan2(-self.y, self.x)

    def __repr__(self):
        return f"P({self.x:.1f}, {self.y:.1f})"


def polar(angle, length=1.0):
    """The page displacement of `length` at `angle` radians anticlockwise from the right."""
    return P(length * math.cos(angle), -length * math.sin(angle))


class Box:
    """An axis-aligned rectangle on the page: left, top, right, bottom."""

    __slots__ = ("left", "top", "right", "bottom")

    def __init__(self, left, top, right, bottom):
        self.left, self.top = min(left, right), min(top, bottom)
        self.right, self.bottom = max(left, right), max(top, bottom)

    def overlaps(self, other, margin=0.0):
        return not (
            self.right + margin <= other.left
            or other.right + margin <= self.left
            or self.bottom + margin <= other.top
            or other.bottom + margin <= self.top
        )

    def inside(self, other):
        return (
            self.left >= other.left
            and self.right <= other.right
            and self.top >= other.top
            and self.bottom <= other.bottom
        )

    def grown(self, margin):
        return Box(self.left - margin, self.top - margin, self.right + margin, self.bottom + margin)

    def nearest(self, point):
        """The point of the box nearest `point`: where a leader line meets the label."""
        return P(min(max(point.x, self.left), self.right), min(max(point.y, self.top), self.bottom))

    def crosses(self, a, b):
        """Whether the segment from a to b passes through the box (Liang and Barsky's clipping)."""
        d = b - a
        low, high = 0.0, 1.0
        for p, q in (
            (-d.x, a.x - self.left),
            (d.x, self.right - a.x),
            (-d.y, a.y - self.top),
            (d.y, self.bottom - a.y),
        ):
            if p == 0.0:
                if q < 0.0:
                    return False
                continue
            t = q / p
            if p < 0.0:
                low = max(low, t)
            else:
                high = min(high, t)
            if low > high:
                return False
        return True


class Frame:
    """Scene coordinates (x right, y up, in a stated unit) to page points, the same scale on both
    axes unless `equal` is False.

    x_range, y_range: the scene's (low, high) shown; box: the page Box they fill."""

    def __init__(self, box, x_range, y_range, equal=True):
        self.box, self.x_range, self.y_range = box, x_range, y_range
        sx = (box.right - box.left) / (x_range[1] - x_range[0])
        sy = (box.bottom - box.top) / (y_range[1] - y_range[0])
        if equal:
            sx = sy = min(sx, sy)
        self.sx, self.sy = sx, sy

    def __call__(self, x, y):
        return P(
            self.box.left + (x - self.x_range[0]) * self.sx,
            self.box.bottom - (y - self.y_range[0]) * self.sy,
        )

    def length(self, scene_length):
        """A scene length along x, in page pixels."""
        return scene_length * self.sx
