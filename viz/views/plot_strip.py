"""The plots of a program's series (docs/language/specification.md, rule 6.6.8): each `ask` of readings with no
moment, against time, under the view. The series of one title share a panel. The whole previewed run is drawn pale,
the part played so far in the curve's colour, and a line marks the clock. Every value is one the simulation read from
its run (simulation.language.answers.series_of); this file only draws them."""

from bisect import bisect_right

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import number, ticks
from viz.chrome import theme

LEFT, RIGHT, HEAD, FOOT, GAP = 76, 20, 20, 22, 6  # pixels
PANEL = 118  # pixels a panel asks for
COLOURS = ("#1f4e9a", "#b0412e", "#2e7d32", "#7b3fa0", "#a86b00", "#00747a")
TIME_UNITS = (("years", 365.25 * 86400.0, 3 * 365.25 * 86400.0), ("days", 86400.0, 3 * 86400.0),
              ("h", 3600.0, 3 * 3600.0), ("min", 60.0, 300.0), ("s", 1.0, 0.0))  # fmt: skip


def panels_of(series):
    """[(title, [(name, Series), ...]), ...]: the series grouped by title, in the program's order."""
    panels = {}
    for name, found in series:
        panels.setdefault(found.title, []).append((name, found))
    return list(panels.items())


class PlotStrip(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(80)
        self._panels = []
        self._now = 0.0

    def show_series(self, series):
        """`series`: [(name of the ask, answers.Series)], or nothing: the strip is then hidden."""
        self._panels = panels_of(series or ())
        if self._panels:
            self.setMinimumHeight(min(3, len(self._panels)) * 96 + FOOT)
        self.setVisible(bool(self._panels))
        self.update()

    def sizeHint(self):
        from PySide6.QtCore import QSize

        return QSize(600, max(1, len(self._panels)) * PANEL + FOOT)

    def set_time(self, now):
        if now != self._now:
            self._now = now
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), self.palette().base())
        if not self._panels:
            painter.end()
            return
        ink = self.palette().text().color()
        painter.setFont(theme.font(painter.font(), "label"))
        times = [t for _, curves in self._panels for _, found in curves for t in found.times]
        start, end = min(times), max(times)
        unit, size = next((name, size) for name, size, least in TIME_UNITS if end - start >= least)
        width = self.width() - LEFT - RIGHT
        high = (self.height() - FOOT) / len(self._panels)
        for k, (title, curves) in enumerate(self._panels):
            box = QRectF(LEFT, k * high + HEAD, width, max(20.0, high - HEAD - GAP))
            self._panel(painter, box, title, curves, start, end, ink)
        painter.setPen(ink)
        span = (end - start) / size or 1.0
        for value in ticks(0.0, span, 8):
            x = LEFT + width * value / span
            painter.drawText(QRectF(x - 40, self.height() - FOOT + 2, 80, 16), Qt.AlignmentFlag.AlignCenter,
                             f"{number(value, 4)} {unit}")
        painter.end()

    def _panel(self, painter, box, title, curves, start, end, ink):
        values = [v for _, found in curves for v in found.values]
        low, top = min(values), max(values)
        if top - low <= 1e-12 * max(abs(top), abs(low), 1.0):
            low, top = low - 1.0, top + 1.0
        pad = 0.08 * (top - low)
        low, top = low - pad, top + pad

        def place(t, v):
            return QPointF(box.left() + box.width() * (t - start) / ((end - start) or 1.0),
                           box.bottom() - box.height() * (v - low) / (top - low))  # fmt: skip

        quiet = QColor(ink)
        quiet.setAlpha(55)
        for value in ticks(low, top, 3):
            y = place(start, value).y()
            painter.setPen(QPen(quiet, 1.0))
            painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
            painter.setPen(ink)
            painter.drawText(QRectF(0, y - 8, LEFT - 6, 16), Qt.AlignmentFlag.AlignRight, number(value, 5))
        painter.setPen(QPen(quiet, 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(box)
        unit = curves[0][1].unit
        heading = f"{title} ({unit})" if unit and not title.endswith(f", {unit}") else title
        painter.setPen(ink)
        painter.drawText(QPointF(box.left(), box.top() - 6), heading)
        metrics = painter.fontMetrics()
        x = box.left() + metrics.horizontalAdvance(heading) + 24
        for index, (name, found) in enumerate(curves):
            colour = QColor(COLOURS[index % len(COLOURS)])
            faint = QColor(colour)
            faint.setAlpha(60)
            past = bisect_right(found.times, self._now + 1e-9)
            for count, pen in ((len(found.times), QPen(faint, 1.4)), (past, QPen(colour, 2.0))):
                if count < 2:
                    continue
                path = QPainterPath(place(found.times[0], found.values[0]))
                for i in range(1, count):
                    path.lineTo(place(found.times[i], found.values[i]))
                painter.setPen(pen)
                painter.drawPath(path)
            now = found.values[max(0, past - 1)]
            painter.setPen(colour)
            painter.setBrush(colour)
            if past:
                painter.drawEllipse(place(found.times[past - 1], now), 3.5, 3.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            label = f"{name.replace('_', ' ')}: {number(now, 5)}"
            painter.drawText(QPointF(x, box.top() - 6), label)
            x += metrics.horizontalAdvance(label) + 18
        if start <= self._now <= end:
            painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DotLine))
            painter.drawLine(place(self._now, low), place(self._now, top))
