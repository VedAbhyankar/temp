"""The lines of E and the equipotentials of charges, drawn over the plane (Tier 11a).

With two charges or more, a line leaves each positive charge and ends on a negative one
(readings.field_line), and the equipotentials, from a grid of phi by marching squares
(readings.equipotentials), cross the lines at right angles. Both are nominal samples for drawing
(A11.16). The lines are traced again only when a charge has moved, and no oftener than ten times
a tracing's own time. Its switch is in the Show menu.
"""

import math
import time

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPen, QPolygonF

from simulation import readings
from viz.formatting import ticks
from viz.projection import SolidProjection

REDRAW = 0.6  # seconds, least, between two tracings: ten times a tracing's own time at most
LINES_PER_CHARGE = 12
STEPS = 60  # per line: enough to leave the region drawn
CELLS = 17  # a grid of middles, past A11.16's COARSE
PHI_LEVELS = 11


def _screen(projection, place):
    if isinstance(projection, SolidProjection):
        z = place[2] if len(place) > 2 else 0.0
        return QPointF(*projection.to_screen(place[0], place[1], z)[:2])
    return QPointF(*projection.to_screen(place[0], place[1]))


class _Metres:
    """A coordinate of a region's corner, as the readings take one: a number as its `value`."""

    def __init__(self, value):
        self.value = value


class ChargeOverlay:
    """Lines of E and the equipotentials of the scene's charges, over the plane."""

    def __init__(self, scene_now):
        self._scene_now = scene_now  # a call giving the window's scene
        self._key, self._at, self._took = None, 0.0, 0.0
        self.lines, self.curves, self.region, self.note = [], [], None, ""

    def show_state(self, snapshot):
        scene = self._scene_now()
        charged = {row["id"]: row["charge"] for row in readings.charge_rows(scene)}
        if len(charged) < 2:  # one charge's own field is radial: nothing to read from its lines
            self.lines, self.curves, self.region, self._key = [], [], None, None
            return
        places = {
            body["id"]: [c["value"] for c in body["x"]["components"]]
            for body in snapshot["objects"]
            if body["id"] in charged
        }
        key = (
            scene.axes,
            tuple((k, round(q.value, 18), tuple(places[k])) for k, q in charged.items()),
        )
        if key == self._key or time.monotonic() < self._at + max(REDRAW, 10.0 * self._took):
            return
        began = time.monotonic()
        self._key = key
        self._trace(scene, charged, places)
        self._at = time.monotonic()
        self._took = self._at - began  # a moving charge is traced for a tenth of the time at most

    def points(self):
        """The corners of the region drawn, for fitting the view."""
        return [] if self.region is None else list(self.region)

    def _trace(self, scene, charged, places):
        axes = min(scene.axes, 3)
        spots = list(places.values())
        low = [min(p[a] for p in spots) for a in range(axes)]
        high = [max(p[a] for p in spots) for a in range(axes)]
        reach = max([h - l for h, l in zip(high, low)] + [0.0]) or 0.2
        margin = 1.2 * reach
        self.region = [
            tuple(l - margin for l in low[:2]) + tuple(low[2:]),
            tuple(h + margin for h in high[:2]) + tuple(high[2:]),
        ]
        step = (reach + 2 * margin) / 90.0
        self.lines = []
        for k, q in charged.items():
            sign = 1.0 if q.value > 0 else -1.0
            for n in range(LINES_PER_CHARGE):
                angle = 2 * math.pi * (n + 0.5) / LINES_PER_CHARGE
                start = list(places[k])
                start[0] += 2.0 * step * math.cos(angle)
                start[1] += 2.0 * step * math.sin(angle)
                found = readings.field_line(scene, start, "E", step, STEPS, sign)
                if len(found) > 3:
                    self.lines.append((found, sign))
        self.curves = []
        if scene.axes == 2:
            region = [[_Metres(v) for v in corner] for corner in self.region]
            self.curves = readings.equipotentials(scene, region, 22, self._levels(scene, region))

    @staticmethod
    def _levels(scene, region):
        samples = readings.field_layers(scene, region, CELLS)
        phi = sorted(s["phi"] for s in samples if s["phi"] is not None)
        if len(phi) < 4:
            return []
        low, high = phi[len(phi) // 12], phi[-1 - len(phi) // 12]
        return [v for v in ticks(low, high, PHI_LEVELS) if v != 0.0] + [0.0]

    def paint(self, painter, projection, view):
        if not self.lines and not self.curves:
            return
        ink = view.palette().text().color()
        faint = QColor(ink)
        faint.setAlpha(70)
        painter.setPen(QPen(faint, 1.0, Qt.PenStyle.DashLine))
        for _, a, b in self.curves:
            painter.drawLine(_screen(projection, a), _screen(projection, b))
        line = QColor(ink)
        line.setAlpha(190)
        painter.setPen(QPen(line, 1.2))
        for found, sign in self.lines:
            inside = [p for p in found if self._within(p)]
            if len(inside) < 2:
                continue
            painter.drawPolyline(QPolygonF([_screen(projection, p) for p in inside]))
            self._arrowhead(painter, projection, inside, sign, line)
        painter.setPen(ink)
        painter.drawText(
            QPointF(10, view.height() - 30),
            "Lines of E and equipotentials: from nominal samples, for drawing (A11.16)",
        )

    def _within(self, place):
        (x0, y0), (x1, y1) = (self.region[0][:2], self.region[1][:2])
        return x0 <= place[0] <= x1 and y0 <= place[1] <= y1

    @staticmethod
    def _arrowhead(painter, projection, points, sign, colour):
        mid = len(points) // 2
        a, b = _screen(projection, points[mid - 1]), _screen(projection, points[mid])
        dx, dy = (b.x() - a.x()) * sign, (b.y() - a.y()) * sign
        size = math.hypot(dx, dy) or 1.0
        ux, uy = dx / size, dy / size
        tip = QPointF(b.x() + 4 * ux, b.y() + 4 * uy)
        painter.setBrush(colour)
        painter.drawPolygon(QPolygonF([
            tip,
            QPointF(tip.x() - 8 * ux + 3.5 * uy, tip.y() - 8 * uy - 3.5 * ux),
            QPointF(tip.x() - 8 * ux - 3.5 * uy, tip.y() - 8 * uy + 3.5 * ux),
        ]))  # fmt: skip
        painter.setBrush(Qt.BrushStyle.NoBrush)
