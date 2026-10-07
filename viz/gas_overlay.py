"""Gases drawn on the plane: each box outlined and named, each disc at its true size, coloured
by its speed on a sequential scale from slow (pale blue) to fast (deep red), with the scale's
key in m/s. Drawing only: every number is the simulation's, from gas_readings.drawing. A gas
in space is drawn as its projection on the plane of x and y (A12.30).
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPen

from viz.projection import SolidProjection

SLOW = QColor(198, 219, 239)
FAST = QColor(165, 15, 21)
KEY_WIDTH, KEY_HEIGHT = 120.0, 10.0  # pixels


def _shade(share):
    share = min(1.0, max(0.0, share))
    return QColor(
        round(SLOW.red() + share * (FAST.red() - SLOW.red())),
        round(SLOW.green() + share * (FAST.green() - SLOW.green())),
        round(SLOW.blue() + share * (FAST.blue() - SLOW.blue())),
    )


class GasOverlay:
    """The gases drawn over the plane, as viz.space_view's overlays are: given each snapshot,
    painted after the bodies; its corners join the region a fitted view shows."""

    def __init__(self):
        self.gases = []

    def show_state(self, snapshot):
        self.gases = snapshot.get("gases", [])

    def points(self):
        """The corners of every gas's box, for fitting the view."""
        return bounds(self.gases)

    def paint(self, painter, projection, view):
        if self.gases:
            ink = view.palette().text().color()
            draw(painter, lambda values: _screen(projection, values), self.gases, ink)


def _screen(projection, values):
    """The pixel of a point of the plane z = 0, in the plane view or the solid view."""
    if isinstance(projection, SolidProjection):
        return QPointF(*projection.to_screen(values[0], values[1], 0.0)[:2])
    return QPointF(*projection.to_screen(values[0], values[1]))


def bounds(gases):
    """The corners of every gas's box, for fitting the view: [(x, y), ...]."""
    corners = []
    for gas in gases:
        x, y = gas["low"][0], gas["low"][1]
        corners += [(x, y), (x + gas["size"][0], y + gas["size"][1])]
    return corners


def draw(painter, to_screen, gases, ink):
    """Each gas's box, its name and its discs, and the speed key at the top left."""
    top = max((gas["top_speed"] for gas in gases), default=0.0)
    for gas in gases:
        x, y = gas["low"][0], gas["low"][1]
        corner, far = to_screen((x, y)), to_screen((x + gas["size"][0], y + gas["size"][1]))
        painter.setPen(QPen(ink, 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(corner, far).normalized())
        painter.drawText(QRectF(corner, far).normalized().topLeft() + QPointF(2, -4), gas["name"])
        painter.setPen(Qt.PenStyle.NoPen)
        for cx, cy, radius, speed in gas["discs"]:
            centre = to_screen((cx, cy))
            edge = to_screen((cx + radius, cy))
            pixels = max(1.2, abs(edge.x() - centre.x()))
            painter.setBrush(QBrush(_shade(speed / top if top else 0.0)))
            painter.drawEllipse(centre, pixels, pixels)
    if top > 0.0:
        _key(painter, ink, top)


def _key(painter, ink, top):
    left, upper = 8.0, 28.0  # under the view's own caption
    gradient = QLinearGradient(left, 0.0, left + KEY_WIDTH, 0.0)
    gradient.setColorAt(0.0, SLOW)
    gradient.setColorAt(1.0, FAST)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(gradient))
    painter.drawRect(QRectF(left, upper, KEY_WIDTH, KEY_HEIGHT))
    painter.setPen(ink)
    painter.drawText(QPointF(left, upper + KEY_HEIGHT + 12), "0")
    painter.drawText(QPointF(left + KEY_WIDTH - 40, upper + KEY_HEIGHT + 12), f"{top:.0f} m/s")
