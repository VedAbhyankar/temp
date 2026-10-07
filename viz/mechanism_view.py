"""The view of systems in generalized coordinates (Tier 10): where each one is.

A system has coordinates, with no bodies to place, so the view draws the places they give: a pendulum's rod and
bob, a bead on its wire, a mass on an orbit. Each system has a colour over one shared scale, with
the path each place has taken; twins lie over their original, and part. Places: readings.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.formatting import number
from viz.plots import PALETTE

RODS = ("pendulum", "double pendulum", "bead on a hoop")  # kinds drawn as rods from the origin
MARGIN = 56
LONGEST_TRAIL = 1500


class MechanismView(QWidget):
    """Each system's places, joined to the origin where a rod holds them, with their paths."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self._rows, self._trails, self._time = [], {}, 0.0

    def overlay_shown(self):
        """A system's picture carries no field overlay."""
        return False

    def show_state(self, rows):
        """rows: readings.lagrangian_systems(scene)."""
        now = max((row["time"] for row in rows), default=0.0)
        if now < self._time or set(self._trails) != {
            (row["name"], k) for row in rows for k in range(len(row["places"]))
        }:
            self._trails = {}  # a reset, or another scene
        self._time = now
        self._rows = list(rows)
        for row in rows:
            for k, place in enumerate(row["places"]):
                trail = self._trails.setdefault((row["name"], k), [])
                if not trail or trail[-1] != tuple(place[:2]):
                    trail.append(tuple(place[:2]))
                del trail[:-LONGEST_TRAIL]
        self.update()

    def _frame(self):
        """The scale (pixels a metre) and the pixel of the origin that fit every path."""
        points = [(0.0, 0.0)] + [p for trail in self._trails.values() for p in trail]
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        width, height = (max(xs) - min(xs)) or 1.0, (max(ys) - min(ys)) or 1.0
        scale = min((self.width() - 2 * MARGIN) / width, (self.height() - 2 * MARGIN) / height)
        centre = QPointF(
            self.width() / 2 - scale * (max(xs) + min(xs)) / 2,
            self.height() / 2 + scale * (max(ys) + min(ys)) / 2,
        )
        return scale, centre

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        if not self._rows:
            painter.setPen(ink)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No systems in the scene")
            painter.end()
            return
        scale, centre = self._frame()

        def at(place):
            return QPointF(centre.x() + scale * place[0], centre.y() - scale * place[1])

        for k, row in enumerate(self._rows):
            colour = QColor(PALETTE[k % len(PALETTE)])
            faint = QColor(colour)
            faint.setAlpha(110)
            for j in range(len(row["places"])):
                trail = self._trails.get((row["name"], j), [])
                if len(trail) > 1:
                    painter.setPen(QPen(faint, 1.4))
                    painter.drawPolyline(QPolygonF([at(p) for p in trail]))
            joined = [(0.0, 0.0)] + [tuple(p[:2]) for p in row["places"]]
            if row["kind"] in RODS:
                painter.setPen(QPen(colour, 2.0))
                painter.drawPolyline(QPolygonF([at(p) for p in joined]))
            painter.setPen(QPen(ink, 1.0))
            painter.setBrush(colour)
            for place in joined[1:]:
                painter.drawEllipse(at(place), 6.0, 6.0)
        painter.setBrush(ink)
        painter.drawEllipse(at((0.0, 0.0)), 3.0, 3.0)
        self._legend(painter, ink)
        self._scale_bar(painter, ink, scale)
        painter.end()

    def _legend(self, painter, ink):
        for k, row in enumerate(self._rows):
            y = 20 + 18 * k
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(PALETTE[k % len(PALETTE)]))
            painter.drawEllipse(QPointF(18, y - 4), 5.0, 5.0)
            painter.setPen(ink)
            painter.drawText(QPointF(30, y), f"{row['name']}: {row['kind']}, {row['method']}")

    def _scale_bar(self, painter, ink, scale):
        """A bar a round number of metres long, at the bottom left."""
        metres = 10.0 ** math.floor(math.log10(80.0 / scale)) if scale > 0 else 1.0
        for multiple in (5.0, 2.0, 1.0):
            if metres * multiple * scale <= 120.0:
                metres *= multiple
                break
        left, y = 18.0, self.height() - 18.0
        painter.setPen(QPen(ink, 1.6))
        painter.drawLine(QPointF(left, y), QPointF(left + metres * scale, y))
        painter.drawText(QPointF(left, y - 5), f"{number(metres, 3)} m")
