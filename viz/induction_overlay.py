"""The induced electric field drawn on the plane: each ramped solenoid outlined and named with
its rate, and at each node of a grid an arrow along the induced E, all of one length, its shade
from pale to deep teal with |E|. The arrows run round the solenoids' axis and close on
themselves: the first field the sandbox draws whose lines end on no charge (A11.25). Drawing
only: every value is the simulation's, from snapshot["induction"] (induction_readings.drawing).
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

from viz.projection import SolidProjection

PALE = QColor(178, 223, 219)
DEEP = QColor(0, 77, 64)
ARROW = 12.0  # pixels
HEAD = 4.0  # pixels


def _shade(share):
    share = min(1.0, max(0.0, share))
    return QColor(
        round(PALE.red() + share * (DEEP.red() - PALE.red())),
        round(PALE.green() + share * (DEEP.green() - PALE.green())),
        round(PALE.blue() + share * (DEEP.blue() - PALE.blue())),
    )


def _screen(projection, values):
    if isinstance(projection, SolidProjection):
        return QPointF(*projection.to_screen(values[0], values[1], 0.0)[:2])
    return QPointF(*projection.to_screen(values[0], values[1]))


class InducedFieldOverlay:
    """The ramped solenoids and their induced E, painted over the plane after the bodies."""

    def __init__(self):
        self.field = None

    def show_state(self, snapshot):
        found = snapshot.get("induction")
        self.field = None if found is None else found.get("field")

    def points(self):
        """Each solenoid's bounding corners, for fitting the view."""
        corners = []
        for coil in (self.field or {}).get("solenoids", []):
            (x, y), r = coil["centre"], coil["radius"]
            corners += [(x - r, y - r), (x + r, y + r)]
        return corners

    def paint(self, painter, projection, view):
        if self.field:
            ink = view.palette().text().color()
            draw(
                painter, lambda values: _screen(projection, values), self.field, ink, view.height()
            )


def draw(painter, to_screen, field, ink, height):
    """The solenoids' outlines and names, the arrows of E, and the key at the bottom left of a
    view `height` pixels tall."""
    samples = field["samples"]
    top = max((math.hypot(*s["E"]) for s in samples), default=0.0)
    for s in samples:
        _arrow(painter, to_screen, s["x"], s["E"], top)
    for coil in field["solenoids"]:
        centre = to_screen(coil["centre"])
        edge = to_screen((coil["centre"][0] + coil["radius"], coil["centre"][1]))
        pixels = abs(edge.x() - centre.x())
        painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(centre, pixels, pixels)
        painter.drawText(
            centre + QPointF(pixels * 0.71 + 3.0, -pixels * 0.71),
            f"{coil['name']}: dB/dt = {coil['rate']:g} T/s",
        )
    painter.setPen(ink)
    painter.drawText(
        QRectF(8.0, height - 46.0, 460.0, 18.0),
        f"induced E, closed loops round a changing B; deepest {top:.3g} V/m",
    )


def _arrow(painter, to_screen, at, e, top):
    size = math.hypot(*e)
    if size == 0.0 or top == 0.0:
        return
    base = to_screen(at)
    ahead = to_screen((at[0] + e[0] / size * 1e-3, at[1] + e[1] / size * 1e-3))
    dx, dy = ahead.x() - base.x(), ahead.y() - base.y()
    length = math.hypot(dx, dy)
    if length == 0.0:
        return
    ux, uy = dx / length, dy / length
    tip = QPointF(base.x() + ux * ARROW, base.y() + uy * ARROW)
    painter.setPen(QPen(_shade(size / top), 1.6))
    painter.drawLine(base, tip)
    for side in (1.0, -1.0):
        painter.drawLine(
            tip,
            QPointF(
                tip.x() - ux * HEAD - side * uy * HEAD * 0.6,
                tip.y() - uy * HEAD + side * ux * HEAD * 0.6,
            ),
        )
