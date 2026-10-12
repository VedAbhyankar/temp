"""The frame's axes and the cross products the scene reads, over the plane or in space (A1.27).

Drawing only. Every number is the simulation's, from the snapshot's "handedness"
(simulation.handedness.snapshot): the three axes of the frame, its handedness and triple
product, and each cross product with the point it is taken about. The axes are drawn from the
origin, x, y and z, labelled with the frame's handedness. Each cross product is an arrow from
its point, a ω of a prescribed wheel about its pole and an r × v of each body about the origin,
to one scale shared by the arrows, labelled with its symbol and value.

A plane has no depth. Its z axis, and a cross product along z, is drawn as a dot where it points
toward the reader and a cross where it points away: a right-handed frame has z toward the reader,
a left-handed frame has z away from it. HandednessOverlay joins the views' overlays (viz.additions),
its switch in the Show menu.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen

from viz.path_overlay import arrow
from viz.projection import PlaneProjection
from viz.solid_view import AXIS_COLOURS

AXIS_LENGTH = 70.0  # pixels: each axis from the origin
LONGEST = 110.0  # pixels: the longest cross product in the view
SHORTEST = 6.0  # pixels: a cross product shorter than this gets its label alone
SYMBOL = 7.0  # pixels: the radius of a dot or cross along z
CROSS_COLOUR = "#00798c"  # the cross products, in a hue no axis uses
TIP = (
    "The frame's axes x, y and z at the origin, labelled with its handedness and triple product, "
    "and each cross product the scene reads through Scene.cross (A1.27): ω of a prescribed wheel "
    "about its pole, r × v of each body about the origin"
)


def _values(figure):
    return [part["value"] for part in figure["components"]]


class HandednessOverlay:
    """The frame's axes and the cross products, kept from each snapshot, painted over the bodies."""

    def __init__(self):
        self.reading = None  # the snapshot's "handedness", or None on a line

    def show_state(self, snapshot):
        self.reading = snapshot.get("handedness")

    def points(self):
        """Nothing: the axes are a frame at the origin, and a cross product lies within the view."""
        return []

    def paint(self, painter, projection, view):
        reading = self.reading
        if reading is None:
            return
        planar = isinstance(projection, PlaneProjection)
        right = reading["handedness"] == "right"
        dims = 2 if planar else 3

        def at(values):
            return view._point(projection, values[:dims])

        origin = [0.0, 0.0, 0.0]
        start = at(origin)
        for axis, figure in enumerate(reading["axes"]):
            unit = _values(figure)
            colour = AXIS_COLOURS[axis]
            if planar and axis == 2:
                self._symbol(painter, start, toward=right, colour=colour)
                painter.setPen(QPen(QColor(colour), 1.0))
                painter.drawText(QPointF(start.x() + SYMBOL + 3, start.y() - SYMBOL), "z")
                continue
            direction = self._direction(start, at(unit))
            if direction is not None:
                arrow(painter, start, direction, AXIS_LENGTH, colour, Qt.PenStyle.SolidLine,
                      "xyz"[axis])  # fmt: skip
        word = "right" if right else "left"
        triple = reading["triple"]["value"]
        painter.setPen(QPen(view.palette().text().color(), 1.0))
        painter.drawText(QPointF(start.x() + 10.0, start.y() + 16.0),
                         f"{word}-handed: x · (y × z) = {triple:+.0f}")  # fmt: skip
        self._cross_products(painter, reading, at, planar, right)

    def _cross_products(self, painter, reading, at, planar, right):
        """Each cross product: an arrow to the one scale of the view, or a dot or cross along z.
        In a plane a left-handed frame's z points away from the reader, so a positive z component
        is drawn as a cross there and a negative one as a dot."""
        found = reading["vectors"]
        largest = max((row["vector"]["magnitude"]["value"] for row in found), default=0.0)
        for index, row in enumerate(found):
            parts, point = _values(row["vector"]), _values(row["at"])
            point = point + [0.0] * (3 - len(point))  # a plane's point lies at z = 0
            where = at(point)
            magnitude = row["vector"]["magnitude"]["value"]
            unit = row["vector"]["unit"]
            if planar:
                z = parts[2]
                if z != 0.0:  # a flat cross product lies along z: its sign is the symbol
                    toward = (z > 0.0) == right  # +z is toward the reader in a right frame
                    self._symbol(painter, where, toward=toward, colour=CROSS_COLOUR)
                label = f"{row['name']}: {row['symbol']} = {z:+.4g} {unit}"
                step = 14.0 * (index + 1)  # each label below the last, where they share a point
                self._label(painter, QPointF(where.x() + SYMBOL + 3, where.y() + step), label)
                continue
            length = LONGEST * magnitude / largest if largest > 0.0 else 0.0
            tip = [p + v for p, v in zip(point, parts)]  # the vector from its point, as a step
            direction = self._direction(where, at(tip))
            label = f"{row['name']}: {row['symbol']} = {magnitude:.4g} {unit}"
            if direction is None:
                continue
            if length >= SHORTEST:
                arrow(painter, where, direction, length, CROSS_COLOUR, Qt.PenStyle.SolidLine, label)
            else:  # a short arrow is too small to see: its label alone
                self._label(painter, QPointF(where.x() + 4.0, where.y() - 4.0), label)

    @staticmethod
    def _label(painter, at, text):
        painter.setPen(QPen(QColor(CROSS_COLOUR), 1.0))
        painter.drawText(at, text)

    @staticmethod
    def _direction(start, end):
        """The unit screen direction from `start` to `end`, or None where they coincide."""
        dx, dy = end.x() - start.x(), end.y() - start.y()
        length = math.hypot(dx, dy)
        return None if length == 0.0 else QPointF(dx / length, dy / length)

    @staticmethod
    def _symbol(painter, at, toward, colour):
        """A dot where the vector points toward the reader, a cross where it points away."""
        painter.setPen(QPen(QColor(colour), 1.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(at, SYMBOL, SYMBOL)
        if toward:
            painter.setBrush(QBrush(QColor(colour)))
            painter.drawEllipse(at, 2.2, 2.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            return
        r = SYMBOL * 0.7
        painter.drawLine(QPointF(at.x() - r, at.y() - r), QPointF(at.x() + r, at.y() + r))
        painter.drawLine(QPointF(at.x() - r, at.y() + r), QPointF(at.x() + r, at.y() - r))
