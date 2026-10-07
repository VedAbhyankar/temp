"""Springs drawn over the plane (Tier 9): a coil from each spring's body to its other end.

A spring stretched past its rest length is drawn in red, one compressed in blue, and a spring
at rest in the ink, each as a zigzag of fixed width so that a long spring and a short one read as
springs. A spring to a wall is drawn to the wall's place. Drawing only: the ends and the stretch
are the simulation's, from readings.springs. Its switch is in the Show menu.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPen, QPolygonF

from viz.paper import ACCENT, BAD
from viz.projection import SolidProjection

WIDTH = 4.0  # pixels each side of the spring's line
PITCH = 7.0  # pixels along it between two turns
TOO_SHORT = 3.0  # pixels: a closer spring is left out


def _screen(projection, place):
    if isinstance(projection, SolidProjection):
        z = place[2] if len(place) > 2 else 0.0
        return QPointF(*projection.to_screen(place[0], place[1], z)[:2])
    return QPointF(*projection.to_screen(place[0], place[1]))


def zigzag(a, b):
    """The points of a coil from a to b: PITCH pixels between turns, WIDTH to each side."""
    dx, dy = b.x() - a.x(), b.y() - a.y()
    length = math.hypot(dx, dy)
    if length < TOO_SHORT:
        return []
    ux, uy = dx / length, dy / length
    turns = max(int(length / PITCH), 2)
    points = [a]
    for k in range(1, turns):
        along, side = length * k / turns, WIDTH if k % 2 else -WIDTH
        points.append(QPointF(a.x() + ux * along - uy * side, a.y() + uy * along + ux * side))
    return points + [b]


class SpringOverlay:
    """The springs of the scene, over the plane and the solid view."""

    def __init__(self, springs_now):
        self._springs_now = springs_now  # a call: the snapshot's springs (readings.springs)
        self.joined = []

    def show_state(self, snapshot):
        places = {
            body["id"]: [c["value"] for c in body["x"]["components"]]
            for body in snapshot["objects"]
        }
        self.joined = []
        for row in self._springs_now(snapshot):
            there = row["anchor"] if row["anchor"] is not None else places.get(row["second"])
            if row["first"] in places and there is not None:
                self.joined.append((places[row["first"]], there, row["stretch"]["value"]))

    def points(self):
        """The far end of every spring, so that a view fits a wall the springs are fixed to."""
        return [tuple(second) for _, second, _ in self.joined]

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        for first, second, stretch in self.joined:
            coil = zigzag(_screen(projection, first), _screen(projection, second))
            if not coil:
                continue
            colour = QColor(ink) if stretch == 0.0 else QColor(BAD if stretch > 0 else ACCENT)
            painter.setPen(QPen(colour, 1.4))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(QPolygonF(coil))
