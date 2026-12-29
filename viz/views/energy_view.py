"""The energy graph: one body's kinetic, potential and mechanical energy against
time, as the simulation reads them from the record of its run
(readings.energy_history), each a line with a faint band for its error range,
as the motion graphs draw theirs.

Two plots share the time axis. Above, all three energies: the kinetic rising
as the potential falls, the mechanical their sum. Below, the mechanical energy
alone, at a scale of its own, with its value at the start as a dashed level
line, drawn in both plots. Forward Euler's drift shows below: in a body's fall
the line climbs away from the start while its band, the error the engine
declares, still holds the starting value. The change since the start written
there is the difference of two values the simulation read out, nominal.

Energy is a diagnostic (A3.5, A3.9): this view reads it after the steps and
nothing here moves or stops anything. The time axis follows the motion graphs'.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import figure_text, nice_ceiling, number, ticks
from viz.views.graph_view import BOTTOM, GAP, LEFT, RIGHT, TOP, thinned

SERIES = (
    ("kinetic", "kinetic K", "#0072B2"),
    ("potential", "potential U", "#009E73"),
    ("mechanical", "mechanical E = K + U", None),  # None: drawn in the ink, widest
)  # each energy: its key in a history row, its name, its colour
START_COLOUR = "#D55E00"  # the starting energy's reference line
NO_HISTORY = "Select a body with a mass: its energy is drawn here."


class EnergyGraph(QWidget):
    """A body's energies against time: all three above, the mechanical energy
    alone below, with its starting value as a reference line."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.show_ranges = True
        self._history = []
        self._name = ""
        self._note = NO_HISTORY
        self._now = 0.0
        self._horizon = 1.0

    def show_state(self, history, name, now, horizon, note=NO_HISTORY):
        """history: readings.energy_history's rows for one body, [] for none;
        name: the body as labelled; now and horizon in seconds, as the motion
        graphs have them; note: what to say when there is no history."""
        self._history, self._name, self._note = list(history), name, note
        self._now = now
        # the run's expected length with a margin; past it, the axis grows in 1-2-5 steps
        self._horizon = 1.04 * horizon if now <= horizon else nice_ceiling(1.25 * now)
        self.update()

    def series(self, key):
        """One energy as drawn: [(t, value, radius)], one per row of the history;
        [] where the history has none (no field: no potential energy)."""
        return [
            (row["time"], row[key]["value"], row[key]["radius"])
            for row in self._history
            if row[key] is not None
        ]

    @property
    def start(self):
        """The mechanical energy at the history's first moment, a figure; None
        without a history."""
        return self._history[0]["mechanical"] if self._history else None

    # --- geometry ---------------------------------------------------------------------

    def _plot_rects(self):
        height = (self.height() - TOP - BOTTOM - GAP) / 2.0
        width = self.width() - LEFT - RIGHT
        return [QRectF(LEFT, TOP + k * (height + GAP), width, height) for k in range(2)]

    def _value_range(self, keys):
        values = []
        for key in keys:
            for _, value, radius in self._thinned(self.series(key)):
                values += [value - radius, value + radius] if self.show_ranges else [value]
        if self.start is not None:
            values.append(self.start["value"])
        if not values:
            return -1.0, 1.0
        low, high = min(values), max(values)
        if high - low < 1e-9 * max(1.0, abs(high)):
            low, high = low - 1.0, high + 1.0
        pad = 0.06 * (high - low)
        return low - pad, high + pad

    @staticmethod
    def _thinned(samples):
        return [samples[i] for i in thinned(len(samples))]

    def _mapper(self, rect, low, high):
        horizon = self._horizon

        def point(t, value):
            return QPointF(
                rect.left() + rect.width() * t / horizon,
                rect.bottom() - rect.height() * (value - low) / (high - low),
            )

        return point

    # --- drawing ----------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        quiet = QColor(ink)
        quiet.setAlpha(70)
        if not self._history:
            painter.setPen(QColor(ink.red(), ink.green(), ink.blue(), 140))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self._note)
            painter.end()
            return
        above, below = self._plot_rects()
        for rect, keys, title in (
            (above, [key for key, _, _ in SERIES], f"{self._name}: energy (J)"),
            (below, ["mechanical"], "mechanical energy E (J), at a scale of its own"),
        ):
            low, high = self._value_range(keys)
            point = self._mapper(rect, low, high)
            self._draw_frame(painter, rect, point, title, low, high, ink, quiet)
            painter.save()
            painter.setClipRect(rect.adjusted(-1, -1, 1, 1))
            for key, _, colour in SERIES:
                if key in keys:
                    self._draw_series(
                        painter, point, key, QColor(colour or ink), key == "mechanical"
                    )
            self._draw_start(painter, rect, point, rect is below)
            painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DotLine))
            painter.drawLine(point(self._now, low), point(self._now, high))
            painter.restore()
        self._draw_legend(painter, above, ink)
        self._draw_change(painter, below, ink)
        painter.end()

    def _draw_frame(self, painter, rect, point, title, low, high, ink, quiet):
        painter.setPen(QPen(quiet, 1.0))
        for value in ticks(low, high, 4):
            y = point(0.0, value).y()
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(ink)
            painter.drawText(
                QRectF(0, y - 8, LEFT - 6, 16), Qt.AlignmentFlag.AlignRight, number(value, 5)
            )
            painter.setPen(QPen(quiet, 1.0))
        for t in ticks(0.0, self._horizon, 8):
            x = point(t, low).x()
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            if rect.bottom() > self.height() - BOTTOM - 2:
                painter.setPen(ink)
                painter.drawText(
                    QRectF(x - 30, rect.bottom() + 4, 60, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{number(t, 5)} s",
                )
                painter.setPen(QPen(quiet, 1.0))
        painter.setPen(QPen(ink, 1.0))
        painter.drawRect(rect)
        painter.drawText(
            QRectF(rect.left() + 6, rect.top() + 2, rect.width() - 12, 16),
            Qt.AlignmentFlag.AlignLeft,
            title,
        )

    def _draw_start(self, painter, rect, point, labelled):
        """The mechanical energy at the start: a dashed level line across the plot,
        over the bands, so a band reaching it shows; `labelled`, named at its end."""
        y = point(0.0, self.start["value"]).y()
        painter.setPen(QPen(QColor(START_COLOUR), 1.6, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        if labelled:
            text = f"E at the start, {figure_text(self.start, 8, terse=True)}"
            wide = painter.fontMetrics().horizontalAdvance(text)
            above = y - 4 if y - 16 > rect.top() + 34 else y + 14
            painter.drawText(QPointF(rect.right() - wide - 8, above), text)

    def _draw_series(self, painter, point, key, colour, widest):
        samples = self._thinned(self.series(key))
        if not samples:
            return
        if self.show_ranges:
            upper = [point(t, value + radius) for t, value, radius in samples]
            lower = [point(t, value - radius) for t, value, radius in reversed(samples)]
            if any(abs(u.y() - l.y()) >= 1.0 for u, l in zip(upper, reversed(lower))):
                band = QColor(colour)
                band.setAlpha(55)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(band))
                painter.drawPolygon(QPolygonF(upper + lower))
        path = QPainterPath(point(samples[0][0], samples[0][1]))
        for t, value, _ in samples[1:]:
            path.lineTo(point(t, value))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(colour, 2.4 if widest else 1.6))
        painter.drawPath(path)

    def _draw_legend(self, painter, rect, ink):
        """Which line is which, and the start's reference line, along the top."""
        metrics = painter.fontMetrics()
        x = rect.left() + 12 + metrics.horizontalAdvance(f"{self._name}: energy (J)") + 24
        entries = [(label, QColor(colour or ink), 2.4 if colour is None else 1.6, False)
                   for key, label, colour in SERIES if self.series(key)]  # fmt: skip
        entries.append(("E at the start", QColor(START_COLOUR), 1.6, True))
        for label, colour, width, dashed in entries:
            style = Qt.PenStyle.DashLine if dashed else Qt.PenStyle.SolidLine
            painter.setPen(QPen(colour, width, style))
            painter.drawLine(QPointF(x, rect.top() + 10), QPointF(x + 18, rect.top() + 10))
            painter.setPen(ink)
            painter.drawText(QPointF(x + 22, rect.top() + 14), label)
            x += 34 + metrics.horizontalAdvance(label)

    def _draw_change(self, painter, rect, ink):
        """Beside the lower plot's title: the mechanical energy now and at the
        start, each with its range, and the change in their nominal values."""
        now, start = self._history[-1]["mechanical"], self.start
        change = now["value"] - start["value"]
        text = (
            f"now {figure_text(now, 8)};  at the start {figure_text(start, 8)};  "
            f"change {'+' if change >= 0 else '−'}{number(abs(change), 6)} J (nominal)"
        )
        painter.setPen(ink)
        painter.drawText(
            QRectF(rect.left() + 6, rect.top() + 18, rect.width() - 12, 16),
            Qt.AlignmentFlag.AlignLeft,
            text,
        )
