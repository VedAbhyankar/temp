"""Springs and strings drawn over the plane and in space: each spring a coil from end to end,
blue while it pulls, red while it pushes, grey when slack; each contact spring a dashed coil;
each string a line through its nodes. Drawing only: every place is the simulation's, from
readings.spring_drawing. In the solid view each end is drawn at its own z (A9.17, A9.8).
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPen, QPolygonF

from simulation.observables import readings
from viz.overlays.projection import SolidProjection

COILS = 8  # zigzags a spring is drawn with
WIDTH = 5.0  # pixels: half the coil's width
PULLS, PUSHES, SLACK = QColor(33, 102, 172), QColor(178, 24, 43), QColor(130, 130, 130)
STRING = QColor(60, 60, 60)


class SpringOverlay:
    """The springs and strings of the scene, as viz.space_view's overlays are: read with each
    snapshot from readings.spring_drawing of the scene `source()` gives, painted after the
    bodies."""

    def __init__(self, source):
        self.source = source
        self.drawn = {"springs": [], "strings": []}

    def show_state(self, snapshot):
        self.drawn = readings.spring_drawing(self.source())

    def points(self):
        """Every spring's ends and string's nodes, for fitting the view."""
        found = [tuple(end[:2]) for spring in self.drawn["springs"] for end in spring["ends"]]
        return found + [tuple(p[:2]) for string in self.drawn["strings"] for p in string["points"]]

    def paint(self, painter, projection, view):
        draw(painter, lambda point: _screen(projection, point), self.drawn)


def _screen(projection, point):
    """The pixel of a point [x, y, z] in the plane view or the solid view."""
    if isinstance(projection, SolidProjection):
        return QPointF(*projection.to_screen(point[0], point[1], point[2])[:2])
    return QPointF(*projection.to_screen(point[0], point[1]))


def coil(start, end, coils=COILS, width=WIDTH):
    """The zigzag from `start` to `end` (QPointF), its points; a straight line when the two
    ends are within a pixel of each other."""
    dx, dy = end.x() - start.x(), end.y() - start.y()
    length = math.hypot(dx, dy)
    if length < 1.0:
        return [start, end]
    side = QPointF(-dy / length * width, dx / length * width)
    points = [start]
    for k in range(1, 2 * coils):
        share = k / (2 * coils)
        middle = QPointF(start.x() + dx * share, start.y() + dy * share)
        points.append(middle + side if k % 2 else middle - side)
    return points + [end]


def draw(painter, to_screen, drawn):
    """Each spring's coil in the colour of its tension's sign, and each string's line."""
    colours = {"pulls": PULLS, "pushes": PUSHES, "slack": SLACK}
    for spring in drawn["springs"]:
        start, end = (to_screen(point) for point in spring["ends"])
        style = Qt.PenStyle.DashLine if spring["kind"] == "contact" else Qt.PenStyle.SolidLine
        painter.setPen(QPen(colours[spring["sign"]], 1.6, style))
        painter.drawPolyline(QPolygonF(coil(start, end)))
    painter.setPen(QPen(STRING, 1.8))
    for string in drawn["strings"]:
        painter.drawPolyline(QPolygonF([to_screen(point) for point in string["points"]]))
