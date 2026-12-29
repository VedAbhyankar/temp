"""The mass graph: each rocket's mass against time, as the simulation recorded it
(simulation.mixins.rockets.rows), one line per rocket in its body's colour, falling
parcel by parcel while a stage burns and dropping at once where a stage is let go,
each drop marked. Beside each line its engine's speed gain so far: the stepped
sum, and the bracket that holds Tsiolkovsky's logarithm.

Every value drawn is one the simulation recorded; this file computes no physics.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import nice_ceiling, number, ticks
from viz.views.graph_view import BOTTOM, LEFT, RIGHT, TOP, thinned

NO_ROCKET = "No rocket in this scene: a rocket's mass is drawn here as it burns."


class MassGraph(QWidget):
    """Each rocket's mass m(t), with its stage drops marked."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 220)
        self._rows, self._colors, self._horizon = [], {}, 1.0

    def show_state(self, rows, colors, now, horizon):
        """rows: simulation.mixins.rockets.rows; colors: body id to colour; now, horizon in s."""
        self._rows, self._colors = list(rows), dict(colors)
        self._horizon = 1.04 * horizon if now <= horizon else nice_ceiling(1.25 * now)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setPen(QColor("#222222"))
        if not self._rows:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, NO_ROCKET)
            return
        top = max(m for row in self._rows for _, m in row["history"]) * 1.05
        legend = TOP + 4 + 14 * len(self._rows)  # one legend line per rocket, above the plot
        plot = QRectF(LEFT, legend, self.width() - LEFT - RIGHT, self.height() - legend - BOTTOM)

        def at(t, m):
            return QPointF(plot.left() + plot.width() * t / self._horizon,
                           plot.bottom() - plot.height() * m / top)  # fmt: skip

        painter.drawRect(plot)
        for value in ticks(0.0, top):
            y = at(0.0, value).y()
            painter.drawText(
                QRectF(0, y - 8, LEFT - 4, 16), Qt.AlignmentFlag.AlignRight, number(value, 4)
            )
        for value in ticks(0.0, self._horizon):
            x = at(value, 0.0).x()
            painter.drawText(
                QRectF(x - 30, plot.bottom() + 2, 60, 16),
                Qt.AlignmentFlag.AlignCenter,
                number(value, 4),
            )
        painter.drawText(
            QRectF(LEFT, plot.bottom() + 12, plot.width(), 14), Qt.AlignmentFlag.AlignRight, "t (s)"
        )
        painter.drawText(QRectF(4, plot.top() - 16, LEFT, 14), Qt.AlignmentFlag.AlignLeft, "m (kg)")
        for index, row in enumerate(self._rows):
            colour = QColor(self._colors.get(row["id"], "#0072B2"))
            pen = QPen(colour, 2)
            painter.setPen(pen)
            history = row["history"]
            points = [at(*history[i]) for i in thinned(len(history))]
            for a, b in zip(points, points[1:]):
                painter.drawLine(a, b)
            for t, dropped in row["drops"]:  # a stage let go: its dry mass, marked
                mark = at(t, 0.0)
                painter.drawLine(QPointF(mark.x(), plot.top()), QPointF(mark.x(), plot.bottom()))
                painter.drawText(
                    QPointF(mark.x() + 3, plot.top() + 12 + 14 * index), f"−{number(dropped, 4)} kg"
                )
            low, high = row["gain bracket"]
            label = (f"{row['name']}: {number(row['mass'], 6)} kg, Δv {number(row['gain stepped'], 7)} m/s, "
                     f"bracket [{number(low, 7)}, {number(high, 7)}]")  # fmt: skip
            painter.drawText(QPointF(LEFT, TOP + 12 + 14 * index), label)
