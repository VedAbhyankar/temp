"""The error graph: how far the simulation is from the calculator at every step,
for one body and one component, as the simulation reads it
(readings.error_history).

Two plots share the time axis. Above, the position: the simulated value less
the calculator's, a line, inside a band of its range, the error the step
declared for it; the calculator itself is the zero line. Below, the velocity,
the same way. Under a constant acceleration forward Euler's position falls
behind by 1/2 a t dt, a line growing in proportion to the time, and its band's
edge rides the zero line: the declared error is the error itself. Its velocity
is exact: a line at zero, with a band of rounding alone.

Nothing here works out an error: every value is the simulation's reading, and
nothing is corrected or used. The time axis follows the motion graphs'.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import nice_ceiling, number, ticks, unit_symbol
from viz.views.graph_view import BOTTOM, GAP, LEFT, RIGHT, TOP, thinned

ERROR_COLOUR = "#D55E00"  # the simulated value less the calculator's
NO_HISTORY = "Select a body: how far its simulation is from the calculator is drawn here."


class ErrorGraph(QWidget):
    """One body's position error and velocity error against time, each with the
    range the simulation declared for it, and the calculator as the zero line."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self._history = []
        self._name = ""
        self._labels = ("x", "v")
        self._axis = 0
        self._note = NO_HISTORY
        self._footnote = None
        self._now = 0.0
        self._horizon = 1.0

    def show_state(self, history, name, axis, labels, now, horizon, note=NO_HISTORY, footnote=None):
        """history: readings.error_history's rows for one body, [] for none;
        axis: the component drawn; labels: the position's and the velocity's
        component names, ("x", "v") on a line, ("y", "v_y") in a plane; now
        and horizon in seconds, as the motion graphs have them."""
        self._history, self._name, self._note = list(history), name, note
        self._footnote = footnote  # drawn under the graphs: why the form stops (A9.25)
        self._axis, self._labels = axis, labels
        self._now = now
        self._horizon = 1.04 * horizon if now <= horizon else nice_ceiling(1.25 * now)
        self.update()

    def series(self, role):
        """One error as drawn: [(t, value, radius)] for "x" or "v", on the axis shown."""
        return [
            (row["time"], row[f"{role}_error"][self._axis]["value"],
             row[f"{role}_error"][self._axis]["radius"])
            for row in self._history
        ]  # fmt: skip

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
        height = (self.height() - TOP - BOTTOM - GAP) / 2.0
        width = self.width() - LEFT - RIGHT
        units = {
            "x": unit_symbol(self._history[0]["x_error"][self._axis]["unit"]),
            "v": unit_symbol(self._history[0]["v_error"][self._axis]["unit"]),
        }
        for k, role in enumerate(("x", "v")):
            rect = QRectF(LEFT, TOP + k * (height + GAP), width, height)
            samples = [self.series(role)[i] for i in thinned(len(self._history))]
            low, high = self._value_range(samples)
            point = self._mapper(rect, low, high)
            symbol = self._labels[k]
            title = (
                f"{self._name}: {symbol} simulated less calculated ({units[role]}), "
                "with the range the step declared"
            )
            self._draw_frame(painter, rect, point, title, low, high, ink, quiet)
            painter.save()
            painter.setClipRect(rect.adjusted(-1, -1, 1, 1))
            self._draw_band(painter, point, samples)
            painter.setPen(QPen(ink, 1.4, Qt.PenStyle.DashLine))
            painter.drawLine(point(0.0, 0.0), point(self._horizon, 0.0))  # the calculator
            self._draw_line(painter, point, samples)
            painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DotLine))
            painter.drawLine(point(self._now, low), point(self._now, high))
            painter.restore()
            last = samples[-1]
            painter.setPen(ink)
            painter.drawText(
                QRectF(rect.left() + 6, rect.top() + 18, rect.width() - 12, 16),
                Qt.AlignmentFlag.AlignLeft,
                f"now {number(last[1], 6)} ± {number(last[2], 2)} {units[role]}; "
                "the dashed line at 0 is the calculator",
            )
        if self._footnote:
            painter.setPen(ink)
            painter.drawText(
                QRectF(LEFT, self.height() - BOTTOM, width, BOTTOM),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                self._footnote,
            )
        painter.end()

    @staticmethod
    def _value_range(samples):
        values = [0.0]
        for _, value, radius in samples:
            values += [value - radius, value + radius]
        low, high = min(values), max(values)
        if high - low < 1e-300:
            low, high = -1.0, 1.0
        pad = 0.1 * (high - low)
        return low - pad, high + pad

    def _mapper(self, rect, low, high):
        horizon = self._horizon

        def point(t, value):
            return QPointF(
                rect.left() + rect.width() * t / horizon,
                rect.bottom() - rect.height() * (value - low) / (high - low),
            )

        return point

    def _draw_frame(self, painter, rect, point, title, low, high, ink, quiet):
        painter.setPen(QPen(quiet, 1.0))
        for value in ticks(low, high, 4):
            y = point(0.0, value).y()
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(ink)
            painter.drawText(
                QRectF(0, y - 8, LEFT - 6, 16), Qt.AlignmentFlag.AlignRight, number(value, 3)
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

    @staticmethod
    def _draw_band(painter, point, samples):
        upper = [point(t, value + radius) for t, value, radius in samples]
        lower = [point(t, value - radius) for t, value, radius in reversed(samples)]
        band = QColor(ERROR_COLOUR)
        band.setAlpha(45)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(band))
        painter.drawPolygon(QPolygonF(upper + lower))

    @staticmethod
    def _draw_line(painter, point, samples):
        path = QPainterPath(point(samples[0][0], samples[0][1]))
        for t, value, _ in samples[1:]:
            path.lineTo(point(t, value))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(ERROR_COLOUR), 2.0))
        painter.drawPath(path)
