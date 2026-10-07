"""Strings drawn over the plane (Tier 9): each node of a string, and the string at rest beneath.

A string's displacement is a few millimetres on a length of tenths of a metre, a line drawn at
true scale. The displacement is drawn larger by a factor written beside the string, 1 where
it is already large enough to see, in the steps 1, 2, 5, 10, and so on. Drawing only: the nodes
are the simulation's, from readings.strings. Its switch is in the Show menu.
"""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPen, QPolygonF

from viz.paper import ACCENT
from viz.spring_overlay import _screen

SHOWN = 70.0  # pixels: the displacement the largest swing is drawn at, where it can be


def exaggeration(true_pixels):
    """The factor, in the steps 1, 2, 5, 10, 20, ..., that draws a swing of `true_pixels` at most
    SHOWN pixels, and no less than 1."""
    if true_pixels <= 0.0:
        return 1
    limit, best, power = SHOWN / true_pixels, 1, 1
    while power < 10**12:
        for step in (1, 2, 5):
            if step * power > limit:
                return best
            best = step * power
        power *= 10
    return best


class StringOverlay:
    """The strings of the scene, over the plane and the solid view."""

    def __init__(self, strings_now):
        self._strings_now = strings_now  # a call: the snapshot's strings (readings.strings)
        self.strings = []

    def show_state(self, snapshot):
        self.strings = [row for row in self._strings_now(snapshot) if row["places"] is not None]

    def points(self):
        """The ends of each string at rest, and a height above and below the middle, so that a
        view with nothing else in it fits the string and its swing."""
        found = []
        for row in self.strings:
            first, last = row["rest"][0], row["rest"][-1]
            reach = 0.12 * max(abs(a - b) for a, b in zip(first, last))
            middle = [(a + b) / 2 for a, b in zip(first, last)]
            found += [tuple(first), tuple(last)]
            for sign in (1, -1):
                found.append(
                    tuple(m + (sign * reach if i == 1 else 0.0) for i, m in enumerate(middle))
                )
        return found

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        for row in self.strings:
            rest = [_screen(projection, p) for p in row["rest"]]
            drawn = [_screen(projection, p) for p in row["places"]]
            swing = max(
                ((d.x() - r.x()) ** 2 + (d.y() - r.y()) ** 2) ** 0.5 for r, d in zip(rest, drawn)
            )
            factor = exaggeration(swing)
            line = [
                QPointF(r.x() + factor * (d.x() - r.x()), r.y() + factor * (d.y() - r.y()))
                for r, d in zip(rest, drawn)
            ]
            faint = QColor(ink)
            faint.setAlpha(80)
            painter.setPen(QPen(faint, 1.0, Qt.PenStyle.DashLine))
            painter.drawLine(rest[0], rest[-1])
            painter.setPen(QPen(QColor(ACCENT), 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(QPolygonF(line))
            painter.setPen(ink)
            note = f"{row['name']}: displacement drawn x{factor}" if factor > 1 else row["name"]
            painter.drawText(QPointF(rest[0].x(), rest[0].y() - 8 - SHOWN), note)
