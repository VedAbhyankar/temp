"""The components of the place against time, beside the path: x(t), y(t) and, in space, z(t).

The path in the plane hides the time it was walked in; each graph here puts it on an axis, and
the two graphs together are the path's two Cartesian components, one above the next on a shared
time axis. A body is a line in its colour and a dot at the present moment, which a dotted
upright line also marks. Every point is one the simulation recorded (readings.track); this file
only chooses where to draw it.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import nice_ceiling, number, ticks

LEFT, RIGHT, TOP, BOTTOM, GAP = 58, 12, 22, 24, 12  # pixels
AXIS_NAMES = ("x", "y", "z")
DOT_RADIUS = 3.5  # pixels: the body's present place on its graph


class ComponentGraphs(QWidget):
    """x(t), y(t) (and z(t)) of every body's recorded place, drawn from readings.track."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(300)
        self.setToolTip("The path's components against time: x(t) above, y(t) below")
        self._tracks = []
        self._now = 0.0
        self._horizon = 1.0
        self._selected = None
        self._extents = {}
        self.axes = 2

    def show_state(self, tracks, now, horizon, selected=None, extents=None):
        """tracks: [readings.track(...)]; now and horizon in seconds; extents: {id: [(low,
        high) per axis]}, where the run previewed to its stop goes, so each vertical axis
        holds the whole run from its start."""
        self._tracks, self._now, self._selected = list(tracks), now, selected
        self._extents = extents or {}
        self.axes = max([t["axes"] for t in self._tracks] or [2])
        self._horizon = 1.04 * horizon if now <= horizon else nice_ceiling(1.25 * now)
        self.update()

    def _rects(self):
        count = max(self.axes, 1)
        height = (self.height() - TOP - BOTTOM - GAP * (count - 1)) / count
        width = self.width() - LEFT - RIGHT
        return [QRectF(LEFT, TOP + k * (height + GAP), width, height) for k in range(count)]

    def value_range(self, axis):
        """(low, high) of one component over every track, padded, for the plot's vertical axis."""
        values = [v for t in self._tracks if axis < t["axes"] for v in t["places"][axis]]
        for extent in self._extents.values():
            if axis < len(extent):
                values += list(extent[axis])
        if not values:
            return -1.0, 1.0
        low, high = min(values), max(values)
        if high - low < 1e-9:
            low, high = low - 1.0, high + 1.0
        pad = 0.06 * (high - low)
        return low - pad, high + pad

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        quiet = QColor(ink)
        quiet.setAlpha(70)
        painter.setPen(ink)
        painter.drawText(
            QRectF(LEFT, 2, self.width() - LEFT, 16),
            Qt.AlignmentFlag.AlignLeft,
            "components of the place against time",
        )
        horizon = max(self._horizon, 1e-9)
        for axis, rect in enumerate(self._rects()):
            low, high = self.value_range(axis)

            def point(t, value, rect=rect, low=low, high=high):
                return QPointF(
                    rect.left() + rect.width() * t / horizon,
                    rect.bottom() - rect.height() * (value - low) / (high - low),
                )

            self._draw_frame(painter, rect, point, axis, low, high, ink, quiet, horizon)
            painter.save()
            painter.setClipRect(rect.adjusted(-1, -1, 1, 1))
            for track in self._tracks:
                if axis < track["axes"]:
                    self._draw_track(painter, point, track, axis)
            painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DotLine))
            painter.drawLine(point(self._now, low), point(self._now, high))
            painter.restore()
        painter.end()

    def _draw_frame(self, painter, rect, point, axis, low, high, ink, quiet, horizon):
        painter.setPen(QPen(quiet, 1.0))
        for value in ticks(low, high, 4):
            y = point(0.0, value).y()
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(ink)
            painter.drawText(
                QRectF(0, y - 8, LEFT - 6, 16), Qt.AlignmentFlag.AlignRight, number(value, 5)
            )
            painter.setPen(QPen(quiet, 1.0))
        last = axis == len(self._rects()) - 1
        for t in ticks(0.0, horizon, 6):
            x = point(t, low).x()
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            if last:
                painter.setPen(ink)
                painter.drawText(
                    QRectF(x - 30, rect.bottom() + 4, 60, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{number(t, 4)} s",
                )
                painter.setPen(QPen(quiet, 1.0))
        painter.setPen(QPen(ink, 1.0))
        painter.drawRect(rect)
        painter.drawText(
            QRectF(rect.left() + 6, rect.top() + 2, 120, 16),
            Qt.AlignmentFlag.AlignLeft,
            f"{AXIS_NAMES[axis]} (m)",
        )

    def _draw_track(self, painter, point, track, axis):
        times, series = track["time"], track["places"][axis]
        if not times:
            return
        colour = QColor(track["color"])
        path = QPainterPath(point(times[0], series[0]))
        for t, value in zip(times[1:], series[1:]):
            path.lineTo(point(t, value))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(colour, 2.6 if track["id"] == self._selected else 1.6))
        painter.drawPath(path)
        painter.setBrush(QBrush(colour))
        painter.setPen(QPen(self.palette().base().color(), 1.0))
        painter.drawEllipse(point(times[-1], series[-1]), DOT_RADIUS, DOT_RADIUS)
