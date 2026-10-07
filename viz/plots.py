"""Small plots for the later tiers' pages, drawn from numbers the simulation read out.

A framed area with ticked axes holds bars about zero (a chain's tensions, a string's modes), a path
over the contours of a grid (a phase portrait) or lines against an axis that may be logarithmic
(twins parting). Drawing only.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.field_overlay import contour_lines
from viz.formatting import number, ticks
from viz.paper import ACCENT, BAD

LEFT, RIGHT, TOP, BOTTOM = 62, 14, 22, 24  # pixels around the framed area
PALETTE = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#8a6d00")  # one colour a series


class FramedPlot(QWidget):
    """A framed area with a title and the ticks of both axes; subclasses paint its content."""

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.title, self.note = title, ""
        self.x_label, self.y_label = "", ""
        self.x_range = self.y_range = (0.0, 1.0)
        self.setMinimumSize(260, 150)

    def area(self):
        return QRectF(LEFT, TOP, self.width() - LEFT - RIGHT, self.height() - TOP - BOTTOM)

    def point(self, x, y):
        """The pixel of a place in the plot's own coordinates."""
        area, (x0, x1), (y0, y1) = self.area(), self.x_range, self.y_range
        return QPointF(
            area.left() + area.width() * (x - x0) / ((x1 - x0) or 1.0),
            area.bottom() - area.height() * (y - y0) / ((y1 - y0) or 1.0),
        )

    def paint_content(self, painter, ink):
        """What the plot holds, drawn inside its area, clipped to it."""

    def x_text(self, value):
        return number(value, 4)

    def y_text(self, value):
        return number(value, 4)

    def y_ticks(self):
        return ticks(*self.y_range, 4)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        faint = QColor(ink)
        faint.setAlpha(60)
        area = self.area()
        if self.note:
            painter.setPen(ink)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.note)
            painter.end()
            return
        for value in self.y_ticks():
            y = self.point(self.x_range[0], value).y()
            if area.top() <= y <= area.bottom():
                painter.setPen(QPen(faint, 1.0))
                painter.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
                painter.setPen(ink)
                painter.drawText(
                    QRectF(0, y - 8, LEFT - 6, 16),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    self.y_text(value),
                )
        for value in ticks(*self.x_range, 6):
            x = self.point(value, self.y_range[0]).x()
            if area.left() <= x <= area.right():
                painter.setPen(QPen(faint, 1.0))
                painter.drawLine(QPointF(x, area.top()), QPointF(x, area.bottom()))
                painter.setPen(ink)
                painter.drawText(
                    QRectF(x - 34, area.bottom() + 3, 68, 16),
                    Qt.AlignmentFlag.AlignHCenter,
                    self.x_text(value),
                )
        painter.save()
        painter.setClipRect(area)
        self.paint_content(painter, ink)
        painter.restore()
        painter.setPen(QPen(ink, 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(area)
        title = " · ".join(t for t in (self.title, self.x_label and f"x: {self.x_label}",
                                       self.y_label and f"y: {self.y_label}") if t)  # fmt: skip
        painter.drawText(QRectF(LEFT, 2, area.width(), 16), Qt.AlignmentFlag.AlignLeft, title)
        painter.end()


class BarPlot(FramedPlot):
    """Bars about zero, one a value: stretched positive in one colour, compressed negative in
    another; the label of the bar under the pointer in its tooltip."""

    def __init__(self, title="", parent=None):
        super().__init__(title, parent)
        self.values, self.labels = [], []
        self.positive, self.negative = QColor(BAD), QColor(ACCENT)
        self.setMouseTracking(True)

    def show_values(self, values, labels=None, note=""):
        self.values, self.labels, self.note = list(values), list(labels or []), note
        most = max((abs(v) for v in self.values), default=0.0) or 1.0
        self.x_range, self.y_range = (0.0, float(max(len(self.values), 1))), (
            -1.1 * most,
            1.1 * most,
        )
        self.update()

    def paint_content(self, painter, ink):
        count = max(len(self.values), 1)
        zero = self.point(0.0, 0.0).y()
        wide = self.area().width() / count
        painter.setPen(QPen(ink, 1.0))
        painter.drawLine(QPointF(self.area().left(), zero), QPointF(self.area().right(), zero))
        painter.setPen(Qt.PenStyle.NoPen)
        for k, value in enumerate(self.values):
            painter.setBrush(self.positive if value >= 0 else self.negative)
            top = self.point(0.0, value).y()
            painter.drawRect(QRectF(self.area().left() + k * wide + 0.12 * wide,
                                    min(top, zero), 0.76 * wide, abs(zero - top)))  # fmt: skip

    def mouseMoveEvent(self, event):
        area = self.area()
        if self.values and area.contains(event.position()):
            k = int((event.position().x() - area.left()) / area.width() * len(self.values))
            k = min(max(k, 0), len(self.values) - 1)
            label = self.labels[k] if k < len(self.labels) else f"{k + 1}"
            self.setToolTip(f"{label}: {number(self.values[k], 5)}")


class PhasePlot(FramedPlot):
    """A system's path in (q, p) over the contours of its Hamiltonian, and its clouds."""

    def __init__(self, parent=None):
        super().__init__("phase portrait", parent)
        self.coordinate = ""
        self.grid, self.path, self.clouds = [], [], []

    def show_phase(self, phase, coordinate, note=""):
        """phase: readings.phase for one system: its path [(q, p), ...], the ranges, H on a
        grid (rows run along p, columns along q) and its clouds' point rings."""
        self.note = note
        if note or phase is None:
            self.path = self.grid = self.clouds = []
            self.update()
            return
        self.path, self.grid = phase["path"], phase["hamiltonian"]
        self.clouds = [ring["points"] for ring in phase.get("clouds", [])]
        (q0, q1), (p0, p1) = phase["q_range"], phase["p_range"]
        padding = 0.05
        self.x_range = (q0 - padding * (q1 - q0 or 1.0), q1 + padding * (q1 - q0 or 1.0))
        self.y_range = (p0 - padding * (p1 - p0 or 1.0), p1 + padding * (p1 - p0 or 1.0))
        self.title = f"phase portrait: momentum p against {coordinate}, over H"
        self.update()

    def paint_content(self, painter, ink):
        if self.grid:
            (q0, q1), (p0, p1) = self.x_range, self.y_range
            rows, columns = len(self.grid), len(self.grid[0])
            xs = [q0 + (q1 - q0) * i / (columns - 1) for i in range(columns)]
            ys = [p0 + (p1 - p0) * j / (rows - 1) for j in range(rows)]
            values = [v for row in self.grid for v in row]
            levels = ticks(min(values), max(values), 9)
            faint = QColor(ink)
            faint.setAlpha(90)
            painter.setPen(QPen(faint, 1.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for level in levels:
                for line in contour_lines(xs, ys, self.grid, level):
                    if len(line) > 1:
                        painter.drawPolyline(QPolygonF([self.point(*p) for p in line]))
        for k, ring in enumerate(self.clouds):
            colour = QColor(PALETTE[(k + 1) % len(PALETTE)])
            painter.setPen(QPen(colour, 1.6))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolygon(QPolygonF([self.point(*p) for p in ring]))
        if len(self.path) > 1:
            painter.setPen(QPen(QColor(PALETTE[0]), 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            drawn = QPainterPath(self.point(*self.path[0]))
            for place in self.path[1:]:
                drawn.lineTo(self.point(*place))
            painter.drawPath(drawn)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(PALETTE[1]))
            painter.drawEllipse(self.point(*self.path[-1]), 4.0, 4.0)


class LinePlot(FramedPlot):
    """Lines of (x, y), the y axis logarithmic where `log` is set; each series named."""

    def __init__(self, title="", log=False, parent=None):
        super().__init__(title, parent)
        self.log, self.series = log, []

    def show_series(self, series, note=""):
        """series: [(name, [(x, y), ...]), ...]; a logarithmic axis drops y <= 0."""
        self.note = note
        self.series = [
            (
                name,
                [(x, math.log10(y) if self.log else y) for x, y in points if not self.log or y > 0],
            )
            for name, points in series
        ]
        points = [p for _, line in self.series for p in line]
        if points:
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            high, low = max(ys), min(ys)
            pad = 0.06 * ((high - low) or 1.0)
            self.x_range, self.y_range = (min(xs), max(xs) or 1.0), (low - pad, high + pad)
        self.update()

    def y_ticks(self):
        low, high = self.y_range
        if not self.log:
            return ticks(low, high, 4)
        decades = [float(k) for k in range(math.ceil(low), math.floor(high) + 1)]
        if len(decades) >= 3:
            return decades
        return [  # under three decades: 1, 2 and 5 of each, so the axis has marks to read
            math.log10(m) + k
            for k in range(math.floor(low), math.floor(high) + 1)
            for m in (1.0, 2.0, 5.0)
            if low <= math.log10(m) + k <= high
        ]

    def y_text(self, value):
        return number(10.0**value, 2) if self.log else number(value, 4)

    def paint_content(self, painter, ink):
        for k, (name, line) in enumerate(self.series):
            if len(line) < 2:
                continue
            painter.setPen(QPen(QColor(PALETTE[k % len(PALETTE)]), 2.0))
            painter.drawPolyline(QPolygonF([self.point(*p) for p in line]))
            painter.setPen(ink)
            painter.drawText(QPointF(self.area().left() + 8, self.area().top() + 14 + 14 * k), name)
